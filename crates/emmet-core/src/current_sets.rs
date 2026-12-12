// SPDX-License-Identifier: AGPL-3.0-or-later
//! What current sets of a subject are built from (E11, D-65): the parts data pack keeps each vehicle set's own parts
//! list since 2015, and `set_parts` returns how many sets match a subject, the newest of them, and the parts they use
//! grouped by what a parts list can tell (windscreens, doors and pillars, fenders and wheels, front and lights,
//! brackets and side studs, hoods and roofs, body), each with how many of the sets use it and their commonest colors.
//! A parts list can't tell a hood from a cab roof: the mined techniques say which part does which.

use std::collections::{BTreeMap, BTreeSet, HashMap};

use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use crate::data::DataDir;
use crate::envelope::{Error, ErrorCode, Result};
use crate::index::Index;
use crate::parts_data::{CREDIT, FAMILIES, PartsData, RECENT_FROM};

/// What `set_parts` looks for.
#[derive(Debug, Clone)]
pub struct Query {
    /// Words from the sets' names or themes: "pickup truck", "police car", "speed champions".
    pub words: String,
    /// Only sets in one family: city, creator, friends, or modular.
    pub family: Option<String>,
    /// The first year counted (default [`DEFAULT_SINCE`]); the pack keeps sets from 2015.
    pub since: i64,
    /// Parts a group, 1 to [`MAX_LIMIT`].
    pub limit: usize,
}

pub const DEFAULT_SINCE: i64 = 2018;
pub const DEFAULT_LIMIT: usize = 8;
pub const MAX_LIMIT: usize = 20;
/// How many of the newest matching sets the answer names.
const NEWEST: usize = 8;
/// How many of the commonest parts the LDraw library lacks the answer names.
const UNPLACEABLE: usize = 5;

/// The groups, in the order a part is tried against them: its category or a word in its name puts it in the first
/// that fits, and the rest are the body.
const GROUPS: &[(&str, &[&str], &[&str])] = &[
    (
        "windscreens and windows",
        &["Windscreens and Fuselage"],
        &["Windscreen", "Glass for", "Window"],
    ),
    ("doors and pillars", &["Panels"], &["Door"]),
    (
        "fenders and wheels",
        &["Wheels and Tyres", "Transportation - Land"],
        &["Wheel", "Mudguard", "Tyre", "Tire"],
    ),
    (
        "front and lights",
        &[],
        &[
            "Grille",
            "Grill",
            "Headlight",
            "Round 1 x 1",
            "Ingot",
            "Gold Bar",
            "Lever",
        ],
    ),
    (
        "brackets and side studs",
        &[],
        &["Bracket", "Stud on", "Studs on", "Jumper"],
    ),
    (
        "hoods and roofs",
        &[
            "Bricks Curved",
            "Bricks Sloped",
            "Bricks Wedged",
            "Plates Wedged",
            "Tiles Round and Curved",
        ],
        &[],
    ),
];
const BODY: &str = "body";

/// The sets that use a part, and by color the sets that use it in that color.
type Uses = (BTreeSet<i64>, BTreeMap<i64, BTreeSet<i64>>);

/// The group a part goes in, from its Rebrickable category and name.
pub fn group_of(category: &str, name: &str) -> &'static str {
    GROUPS
        .iter()
        .find(|(_, cats, words)| cats.contains(&category) || words.iter().any(|w| name.contains(w)))
        .map_or(BODY, |(g, _, _)| g)
}

/// One set that matched.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct SetRef {
    pub set: String,
    pub name: String,
    pub year: u16,
    /// The theme and the themes above it: "City > Fire".
    pub theme: String,
}

/// One part the matching sets use.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct SetPart {
    /// The LDraw id, for m.add.
    pub id: String,
    pub name: String,
    /// How many of the matching sets use it, in any color.
    pub sets: u32,
    /// Its commonest colors in those sets, most sets first (up to 3), as Rebrickable names them.
    pub colors: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct PartGroup {
    pub group: String,
    pub parts: Vec<SetPart>,
}

/// What `set_parts` returns.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct SetParts {
    pub words: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub family: Option<String>,
    pub since: i64,
    /// How many vehicle sets matched.
    pub sets: usize,
    /// The newest of them, newest first.
    pub newest: Vec<SetRef>,
    /// The parts they use by group, each group's parts by how many sets use them. A part one set alone uses is left
    /// out when more than three sets matched.
    pub groups: Vec<PartGroup>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub notes: Vec<String>,
    pub credit: String,
}

const STOP: [&str; 8] = ["a", "an", "the", "of", "and", "with", "for", "lego"];

/// A name's words as both searches compare them: lowercase letters and digits, a hyphen inside a word dropped
/// ("Pick-Up" is "pickup"), a plural's s dropped.
pub fn tokens(s: &str) -> Vec<String> {
    let joined: String = s
        .char_indices()
        .filter(|&(i, c)| {
            !(c == '-'
                && s[..i].chars().next_back().is_some_and(char::is_alphanumeric)
                && s[i + 1..].chars().next().is_some_and(char::is_alphanumeric))
        })
        .map(|(_, c)| c)
        .collect();
    joined
        .split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty() && !STOP.contains(&w.to_lowercase().as_str()))
        .map(|w| {
            let w = w.to_lowercase();
            match w.strip_suffix('s') {
                Some(s) if s.len() > 2 && !s.ends_with('s') => s.to_string(),
                _ => w,
            }
        })
        .collect()
}

fn bad(m: String, hint: &str) -> Error {
    Error::new(ErrorCode::ParamInvalid, m, hint)
}

/// Checks a query's values: `PARAM_INVALID` for no words, a family that isn't one, a year before the pack's sets, or
/// a limit outside 1 to 20.
pub fn check_query(q: &Query) -> Result<()> {
    if tokens(&q.words).is_empty() {
        return Err(bad(
            format!("words {:?} has nothing to search for.", q.words),
            "Say what the subject is in a few words, like \"pickup truck\" or \"police car\".",
        ));
    }
    if let Some(f) = &q.family
        && (f == "all" || !FAMILIES.contains(&f.as_str()))
    {
        return Err(bad(
            format!("family {f:?} isn't one the pack counts."),
            "Use city, creator, friends, or modular, or leave it out for every theme.",
        ));
    }
    if q.since < RECENT_FROM {
        return Err(bad(
            format!("since {} is before {RECENT_FROM}.", q.since),
            "The pack keeps vehicle sets from 2015 on: ask for 2015 or later.",
        ));
    }
    if !(1..=MAX_LIMIT).contains(&q.limit) {
        return Err(bad(
            format!("limit {} is outside 1 to {MAX_LIMIT}.", q.limit),
            "Ask for 1 to 20 parts a group.",
        ));
    }
    Ok(())
}

/// The parts current vehicle sets of a subject use (E11, D-65).
pub fn set_parts(data: &DataDir, q: &Query) -> Result<SetParts> {
    check_query(q)?;
    let Some(pack) = PartsData::open(data)? else {
        return Err(no_lists());
    };
    let index = Index::ensure(data)?;
    find(&pack, &index, q)
}

fn no_lists() -> Error {
    Error::new(
        ErrorCode::LibraryMissing,
        "The parts data pack has no sets' parts lists.",
        "Update Emmet: its parts data pack from E11 on keeps each vehicle set's parts.",
    )
}

/// [`set_parts`] over an open pack.
pub fn find(pack: &PartsData, index: &Index, q: &Query) -> Result<SetParts> {
    check_query(q)?;
    let Some(sets) = pack.vehicle_sets()? else {
        return Err(no_lists());
    };
    let want = tokens(&q.words);
    let matched: Vec<_> = sets
        .into_iter()
        .filter(|s| s.year >= q.since)
        .filter(|s| q.family.as_ref().is_none_or(|f| s.families.split(' ').any(|x| x == f)))
        .filter(|s| {
            let have: BTreeSet<String> = tokens(&format!("{} {}", s.name, s.theme)).into_iter().collect();
            want.iter().any(|w| have.contains(w))
        })
        .collect();
    let mut out = SetParts {
        words: q.words.clone(),
        family: q.family.clone(),
        since: q.since,
        sets: matched.len(),
        newest: Vec::new(),
        groups: Vec::new(),
        notes: Vec::new(),
        credit: CREDIT.into(),
    };
    if matched.is_empty() {
        out.notes.push(format!(
            "No vehicle set since {}{} has {:?} in its name or theme: try fewer or plainer words, or another family.",
            q.since,
            q.family.as_ref().map(|f| format!(" in {f}")).unwrap_or_default(),
            q.words
        ));
        return Ok(out);
    }
    let mut newest: Vec<_> = matched.iter().collect();
    newest.sort_by(|a, b| b.year.cmp(&a.year).then_with(|| a.num.cmp(&b.num)));
    out.newest = newest
        .iter()
        .take(NEWEST)
        .map(|s| SetRef {
            set: s.num.clone(),
            name: s.name.clone(),
            year: s.year as u16,
            theme: s.theme.clone(),
        })
        .collect();

    // part → the sets using it, and (color → the sets using it in that color).
    let mut uses: HashMap<String, Uses> = HashMap::new();
    for (set, part, color) in pack.vehicle_set_parts(&matched.iter().map(|s| s.id).collect::<Vec<_>>())? {
        let e = uses.entry(part).or_default();
        e.0.insert(set);
        e.1.entry(color).or_default().insert(set);
    }
    let floor = if matched.len() > 3 { 2 } else { 1 };
    let mut ranked: Vec<(String, usize)> = uses
        .iter()
        .filter(|(_, (s, _))| s.len() >= floor)
        .map(|(p, (s, _))| (p.clone(), s.len()))
        .collect();
    ranked.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    let mut groups: BTreeMap<&'static str, Vec<SetPart>> = BTreeMap::new();
    let mut unplaceable: Vec<String> = Vec::new();
    for (rb, n) in ranked {
        let Some((name, category)) = pack.part_and_category(&rb)? else {
            continue;
        };
        let group = group_of(&category, &name);
        let list = groups.entry(group).or_default();
        if list.len() == q.limit {
            continue;
        }
        let Some((id, part)) = (match pack.ldraw_part(index, &rb)? {
            Some(id) => index.part(&id)?.map(|p| (id, p)),
            None => None,
        }) else {
            if unplaceable.len() < UNPLACEABLE {
                unplaceable.push(format!("{rb} {name} ({n} sets)"));
            }
            continue;
        };
        if part.flags.iter().any(|f| f == "printed" || f == "sticker") || list.iter().any(|p| p.id == id) {
            continue;
        }
        let mut colors: Vec<(&i64, usize)> = uses[&rb].1.iter().map(|(c, s)| (c, s.len())).collect();
        colors.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(b.0)));
        let mut names = Vec::new();
        for (c, _) in colors.into_iter().take(3) {
            names.push(pack.rebrickable_color_name(*c)?.unwrap_or_else(|| c.to_string()));
        }
        list.push(SetPart {
            id,
            name: part.name,
            sets: n as u32,
            colors: names,
        });
    }
    if !unplaceable.is_empty() {
        out.notes.push(format!(
            "Common in these sets but not in the LDraw library, so not listed: {}. Build that job with the listed parts.",
            unplaceable.join("; ")
        ));
    }
    for (g, _, _) in GROUPS.iter().chain(std::iter::once(&(BODY, &[][..], &[][..]))) {
        if let Some(parts) = groups.remove(g).filter(|p| !p.is_empty()) {
            out.groups.push(PartGroup {
                group: g.to_string(),
                parts,
            });
        }
    }
    Ok(out)
}

/// `set_parts`' summary: the sets, then a line a group.
pub fn text(r: &SetParts) -> String {
    if r.sets == 0 {
        return r.notes.join("\n");
    }
    let newest: Vec<String> = r
        .newest
        .iter()
        .map(|s| format!("{} {} ({})", s.set, s.name, s.year))
        .collect();
    let mut lines = vec![format!(
        "{} vehicle sets since {}{} match {:?}. Newest: {}.",
        r.sets,
        r.since,
        r.family.as_ref().map(|f| format!(" in {f}")).unwrap_or_default(),
        r.words,
        newest.join(", ")
    )];
    for g in &r.groups {
        let parts: Vec<String> = g
            .parts
            .iter()
            .map(|p| format!("{} {} ({} sets; {})", p.id, p.name, p.sets, p.colors.join(", ")))
            .collect();
        lines.push(format!("{}: {}", g.group, parts.join("; ")));
    }
    lines.extend(r.notes.iter().cloned());
    lines.push(format!("{}.", r.credit));
    lines.join("\n")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_hyphen_inside_a_word_joins_it() {
        assert_eq!(tokens("Pick-Up Tow Truck"), ["pickup", "tow", "truck"]);
        assert_eq!(tokens("Off-Road 4x4 - Cars"), ["offroad", "4x4", "car"]);
    }

    #[test]
    fn a_part_goes_in_the_first_group_that_fits() {
        assert_eq!(
            group_of("Windscreens and Fuselage", "Windscreen 2 x 6 x 2, Thin Top"),
            "windscreens and windows"
        );
        assert_eq!(
            group_of("Plates Special", "Plate Special 1 x 2 with Door Rail"),
            "doors and pillars"
        );
        assert_eq!(
            group_of("Transportation - Land", "Wheel Arch, Mudguard 4 x 2 x 2 1/2"),
            "fenders and wheels"
        );
        assert_eq!(
            group_of("Bricks Special", "Brick Special 1 x 2 with Grille"),
            "front and lights"
        );
        assert_eq!(
            group_of("Plates Special", "Bracket 1 x 2 - 1 x 2 Inverted"),
            "brackets and side studs"
        );
        assert_eq!(
            group_of("Bricks Wedged", "Brick Wedged, Curved Triple 4 x 6 x 2/3 with 4 Studs"),
            "hoods and roofs"
        );
        assert_eq!(group_of("Plates", "Plate 2 x 3"), "body");
    }
}
