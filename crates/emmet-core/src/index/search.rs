// SPDX-License-Identifier: AGPL-3.0-or-later
//! Parts search (plan section 12): dimensions first, then FTS5 with BM25 over the words left, with synonyms, then
//! boosts for plain, current parts. Budget: 20 ms a query.

use rusqlite::params_from_iter;
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use super::{Index, Size, db, dims, split_list};
use crate::envelope::Result;

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct SearchHit {
    pub id: String,
    pub name: String,
    pub category: String,
    pub size: Option<Size>,
    /// Colors the part was produced in, or None until the parts data pack (3B) is installed.
    pub colors_count: Option<u32>,
    pub flags: Vec<String>,
    /// Sets since 2015 that use the part, in any color (E2, D-58); None without a pack that has the counts.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recent_sets: Option<u32>,
    /// The last year a set used the part; None when the pack doesn't know.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub last_year: Option<u16>,
    /// For a part no set has used after 2010: the part current sets use instead.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub current: Option<String>,
}

impl SearchHit {
    /// How widely current sets use the part, for a result line: " · in 1,240 sets since 2015", or for a part no set
    /// has used after 2010, " · last in a set in 1998; current sets use 3040b"; empty when the pack doesn't say.
    pub fn use_text(&self) -> String {
        let thousands = |n: u32| {
            let s = n.to_string();
            let mut out = String::new();
            for (i, c) in s.chars().enumerate() {
                if i > 0 && (s.len() - i).is_multiple_of(3) {
                    out.push(',');
                }
                out.push(c);
            }
            out
        };
        match (self.recent_sets, self.last_year) {
            (_, Some(y)) if y < 2011 => match &self.current {
                Some(c) => format!(" · last in a set in {y}; current sets use {c}"),
                None => format!(" · last in a set in {y}"),
            },
            (Some(0), _) => " · in no set since 2015".into(),
            (Some(1), _) => " · in 1 set since 2015".into(),
            (Some(n), _) => format!(" · in {} sets since 2015", thousands(n)),
            (None, _) => String::new(),
        }
    }
}

/// The most a part's use in current sets lifts it in search: less than one stud of size mismatch (4) or a printed or
/// obsolete flag (5, 6), so it never lifts a part of the wrong size or a flagged one over a plain match; among parts
/// that match about as well (a word more in the name, an inverted shape), it puts the ones current sets use first (E2).
pub const RECENT_BOOST_MAX: f64 = 1.5;

/// How much a part's use in `sets` recent sets lifts it, from 0 for none up to [`RECENT_BOOST_MAX`].
pub fn recent_boost(sets: u32) -> f64 {
    (0.18 * (1.0 + sets as f64).ln()).min(RECENT_BOOST_MAX)
}

const STOPWORDS: &[&str] = &["a", "an", "and", "the", "with", "of", "for", "x", "by", "in", "on"];

/// A word as FTS5 sees it, plurals folded: "bricks" → "brick", "glass" stays.
fn stem(w: &str) -> String {
    if w.len() > 3 && w.ends_with('s') && !w.ends_with("ss") {
        w[..w.len() - 1].to_string()
    } else {
        w.to_string()
    }
}

fn words(text: &str) -> Vec<String> {
    text.split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .map(str::to_lowercase)
        .filter(|w| !STOPWORDS.contains(&w.as_str()))
        .map(|w| stem(&w))
        .collect()
}

fn term(w: &str) -> String {
    format!("\"{}\"*", w.replace('"', ""))
}

impl Index {
    pub fn search(&self, query: &str, category: Option<&str>, limit: usize) -> Result<Vec<SearchHit>> {
        self.search_ranked(query, category, limit, &|_| Ok(0.0))
    }

    /// [`Index::search`], with `boost(id)` taken off each candidate's score before the cut to `limit`: how widely
    /// current sets use it (E2), at most [`RECENT_BOOST_MAX`]. Only the candidates within that much of the cut can
    /// change it, so only they are asked; a failed lookup fails the search.
    pub fn search_ranked(
        &self,
        query: &str,
        category: Option<&str>,
        limit: usize,
        boost: &dyn Fn(&str) -> Result<f64>,
    ) -> Result<Vec<SearchHit>> {
        let parsed = dims::parse(query);
        let tokens = words(&parsed.rest);
        if tokens.is_empty() && parsed.dims.is_empty() {
            return Ok(Vec::new());
        }
        let synonyms = self.part_synonyms()?;
        let group = |t: &String| {
            let mut alts = vec![term(t)];
            // Keys are folded like query words, so "points" and "leaves" match their entries.
            for (_, to) in synonyms.iter().filter(|(from, _)| stem(&from.to_lowercase()) == *t) {
                let ws = words(to);
                if !ws.is_empty() {
                    alts.push(format!(
                        "({})",
                        ws.iter().map(|w| term(w)).collect::<Vec<_>>().join(" AND ")
                    ));
                }
            }
            format!("({})", alts.join(" OR "))
        };
        let groups: Vec<String> = tokens.iter().map(group).collect();
        let mut hits = self.run(&groups.join(" AND "), &tokens, &parsed.dims, category)?;
        if hits.is_empty() && groups.len() > 1 {
            hits = self.run(&groups.join(" OR "), &tokens, &parsed.dims, category)?;
        }
        hits.sort_by(|a, b| a.0.total_cmp(&b.0).then_with(|| a.1.id.cmp(&b.1.id)));
        // A candidate scoring worse than the cut plus the largest boost stays out whatever it's given; with fewer
        // candidates than the limit there's no cut, and every one is boosted.
        let cut = hits
            .get(limit.saturating_sub(1))
            .map_or(f64::INFINITY, |h| h.0 + RECENT_BOOST_MAX);
        for (score, hit) in hits.iter_mut().take_while(|(s, _)| *s <= cut) {
            *score -= boost(&hit.id)?.clamp(0.0, RECENT_BOOST_MAX);
        }
        hits.sort_by(|a, b| a.0.total_cmp(&b.0).then_with(|| a.1.id.cmp(&b.1.id)));
        let known_colors = self
            .conn()
            .query_row("SELECT count(*) > 0 FROM elements", [], |r| r.get::<_, bool>(0));
        let known_colors = known_colors.map_err(db)?;
        let mut out: Vec<SearchHit> = hits.into_iter().take(limit).map(|(_, h)| h).collect();
        if known_colors {
            for h in &mut out {
                let n = self.conn().query_row(
                    "SELECT count(DISTINCT color_code) FROM elements WHERE part_id = ?",
                    [&h.id],
                    |r| r.get::<_, u32>(0),
                );
                h.colors_count = n.ok();
            }
        }
        Ok(out)
    }

    fn part_synonyms(&self) -> Result<Vec<(String, String)>> {
        let mut stmt = self
            .conn()
            .prepare_cached("SELECT term, expands_to FROM synonyms")
            .map_err(db)?;
        let rows = stmt.query_map([], |r| Ok((r.get(0)?, r.get(1)?))).map_err(db)?;
        rows.collect::<std::result::Result<_, _>>().map_err(db)
    }

    /// Candidates with their score (lower is better).
    fn run(&self, fts: &str, tokens: &[String], dims: &[f64], category: Option<&str>) -> Result<Vec<(f64, SearchHit)>> {
        let mut sql = String::new();
        let mut args: Vec<rusqlite::types::Value> = Vec::new();
        if tokens.is_empty() {
            sql.push_str(
                "SELECT p.id, p.name, p.category, p.size_x, p.size_y, p.size_z, p.flags, 0.0 FROM parts p WHERE 1",
            );
        } else {
            sql.push_str(
                "SELECT p.id, p.name, p.category, p.size_x, p.size_y, p.size_z, p.flags, bm25(parts_fts, 10.0, 4.0, 1.0)
                 FROM parts_fts JOIN parts p ON p.rowid = parts_fts.rowid WHERE parts_fts MATCH ?",
            );
            args.push(fts.to_string().into());
        }
        if dims.len() >= 2 {
            // A part matches by its measured body size, or by the dimensions its name gives (a window's glass, a
            // hinge half). The third number is a height in bricks (3 plates), as LDraw names write it.
            let (a, b) = (dims[0], dims[1]);
            sql.push_str(
                " AND (((abs(p.size_x - ?) < 0.3 AND abs(p.size_y - ?) < 0.3) OR (abs(p.size_x - ?) < 0.3 AND abs(p.size_y - ?) < 0.3))",
            );
            args.extend([a, b, b, a].map(Into::into));
            if let Some(&h) = dims.get(2) {
                sql.push_str(" AND abs(p.size_z - ?) < 1.0");
                args.push((3.0 * h).into());
            }
            sql.push_str(" OR (' ' || p.name || ' ') LIKE ? OR (' ' || p.name || ' ') LIKE ?)");
            let named = |order: &[f64]| {
                format!(
                    "% {} %",
                    order.iter().map(|d| dim_text(*d)).collect::<Vec<_>>().join(" x ")
                )
            };
            let mut swapped = dims.to_vec();
            swapped.swap(0, 1);
            args.push(named(dims).into());
            args.push(named(&swapped).into());
        }
        if let Some(c) = category {
            sql.push_str(" AND lower(p.category) = lower(?)");
            args.push(c.to_string().into());
        }
        let mut stmt = self.conn().prepare_cached(&sql).map_err(db)?;
        let rows = stmt
            .query_map(params_from_iter(args), |r| {
                let size = match (
                    r.get::<_, Option<f64>>(3)?,
                    r.get::<_, Option<f64>>(4)?,
                    r.get::<_, Option<f64>>(5)?,
                ) {
                    (Some(x), Some(y), Some(z)) => Some(Size { x, y, z }),
                    _ => None,
                };
                let flags: String = r.get(6)?;
                let hit = SearchHit {
                    id: r.get(0)?,
                    name: r.get(1)?,
                    category: r.get(2)?,
                    size,
                    colors_count: None,
                    flags: split_list(&flags),
                    recent_sets: None,
                    last_year: None,
                    current: None,
                };
                Ok((r.get::<_, f64>(7)?, hit))
            })
            .map_err(db)?;
        let mut out = Vec::new();
        for row in rows {
            let (bm25, hit) = row.map_err(db)?;
            out.push((bm25 + penalty(&hit, tokens) + dims_penalty(&hit, dims), hit));
        }
        Ok(out)
    }
}

/// With dimensions in the query, the exact size and the size in the name rank first: the filter lets near sizes
/// and name-only matches through, and a query of dimensions alone has no BM25 to sort by.
fn dims_penalty(hit: &SearchHit, dims: &[f64]) -> f64 {
    if dims.len() < 2 {
        return 0.0;
    }
    let (a, b) = (dims[0], dims[1]);
    let off = hit.size.map_or(2.0, |s| {
        ((s.x - a).abs() + (s.y - b).abs()).min((s.x - b).abs() + (s.y - a).abs())
    });
    let phrase = |x: f64, y: f64| format!(" {} x {} ", dim_text(x), dim_text(y));
    let named = format!(" {} ", hit.name);
    let in_name = named.contains(&phrase(a, b)) || named.contains(&phrase(b, a));
    4.0 * off + if in_name { -1.5 } else { 0.0 }
}

/// A dimension as LDraw names write it: "2", "0.667".
fn dim_text(d: f64) -> String {
    let s = format!("{:.3}", d);
    s.trim_end_matches('0').trim_end_matches('.').to_string()
}

/// Boosts plain, current parts: moved (alias) and hidden parts always sink; printed, obsolete, and sticker parts sink
/// unless the query asks for them, and so do corner shapes ("Corner Round" for "4x4 round") and inverted slopes; a
/// category named in the query rises; and each word of the name costs a little.
fn penalty(hit: &SearchHit, tokens: &[String]) -> f64 {
    let asked = |w: &str| tokens.iter().any(|t| t.starts_with(w));
    let mut p = 0.0;
    for f in &hit.flags {
        p += match f.as_str() {
            "alias" => 6.0,
            "obsolete" if !asked("obsolete") => 6.0,
            "hidden" => 4.0,
            "printed" if !asked("print") && !asked("pattern") => 5.0,
            "sticker" if !asked("sticker") => 8.0,
            "shortcut" => 1.0,
            _ => 0.0,
        };
    }
    let plain = hit
        .id
        .trim_end_matches(|c: char| c.is_ascii_lowercase())
        .chars()
        .all(|c| c.is_ascii_digit());
    if !plain {
        p += 0.5;
    }
    if !asked("corner") && hit.name.split_whitespace().any(|w| w == "Corner") {
        p += 1.5;
    }
    // An inverted slope is the underside of a curve, another job than the slope the words name (E2).
    if !asked("invert") && hit.name.split_whitespace().any(|w| w == "Inverted") {
        p += 1.0;
    }
    if tokens.iter().any(|t| t == &hit.category.to_lowercase()) {
        p -= 2.0;
    }
    p + 0.15 * hit.name.split_whitespace().count() as f64
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn use_text_says_how_current_sets_use_a_part() {
        let hit = |recent: Option<u32>, last: Option<u16>, current: Option<&str>| SearchHit {
            id: "x".into(),
            name: "X".into(),
            category: "Brick".into(),
            size: None,
            colors_count: None,
            flags: vec![],
            recent_sets: recent,
            last_year: last,
            current: current.map(String::from),
        };
        assert_eq!(
            hit(Some(1240), Some(2026), None).use_text(),
            " · in 1,240 sets since 2015"
        );
        assert_eq!(hit(Some(1), Some(2016), None).use_text(), " · in 1 set since 2015");
        assert_eq!(
            hit(Some(0), Some(1998), Some("3040b")).use_text(),
            " · last in a set in 1998; current sets use 3040b"
        );
        assert_eq!(hit(None, None, None).use_text(), "");
    }

    #[test]
    fn the_boost_grows_with_use_up_to_its_cap() {
        assert_eq!(recent_boost(0), 0.0);
        assert!(recent_boost(10) < recent_boost(1000));
        assert_eq!(recent_boost(u32::MAX), RECENT_BOOST_MAX);
    }
}
