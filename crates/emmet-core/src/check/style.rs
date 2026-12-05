// SPDX-License-Identifier: AGPL-3.0-or-later
//! Style measures (session E1, D-57): how close a build is to what current figure-scale sets do
//! (`docs/spec/expert-style.md`). They're numbers in the validation's `style` block, not findings: E5 turns some into
//! warnings. Every measure reads the same prepared model the rules do.
//!
//! - Exposed studs: a stud facing up that nothing mates with and no part's body covers, on a part the model hasn't
//!   marked studded (`m.studded`, a truck bed, a roof to stand on) or ground (a baseplate, `m.ground`).
//! - The shaping share: parts that shape an outline or smooth a face (curved and inverted slopes, wedges, tiles, round
//!   parts, side-stud parts, brackets, clips, bars, hinges, panels, arches, mudguards, windscreens).
//! - The basic share: plain bricks and plates, named by their size alone ("Brick 1 x 6", "Plate 2 x 6").
//! - The newer share: parts first used in a set in 2010 or later (the 2 x 2 curved slope, 2014), from the parts data
//!   pack: how much of the build is the parts current sets are made of. Unknown without a pack.
//! - The dated share: parts no set has used since 2010, from the pack (unknown without one).
//! - The footprint: the model's width and length in studs (width the shorter) and its height in plates.

use std::collections::HashSet;

use glam::DVec3;
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use super::connectors::{Gender, Kind};
use super::{Model, Options};
use crate::envelope::Result;
use crate::index::Index;
use crate::parts_data::PartsData;

/// The last year a set may have used a part for it to count as current, not dated.
pub const DATED_BEFORE: u16 = 2011;
/// The first year a part may have been in a set for it to count as newer.
pub const NEWER_FROM: u16 = 2010;

/// LDraw's up is −Y.
const UP: DVec3 = DVec3::new(0.0, -1.0, 0.0);
/// A stud's radius and height in LDU (6 and 4); a cylinder within these counts as a stud.
const STUD_RADIUS: (f64, f64) = (5.5, 6.5);
const STUD_LEN: f64 = 4.5;
/// How far above a stud's tip another part's body covers it.
const COVER: f64 = 2.0;
/// How far a connection's seat may be from a stud and still be that stud's.
const SEAT: f64 = 1.5;

/// The validation's `style` block.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct Style {
    /// Placements with a known part.
    pub parts: usize,
    /// Studs facing up that nothing mates with or covers, outside studded and ground parts.
    pub exposed_studs: usize,
    /// `exposed_studs` per 100 parts, to one decimal.
    pub exposed_per_100: f64,
    /// Parts that shape an outline or smooth a face, as a share of `parts` (0 to 1, two decimals).
    pub shaping: f64,
    /// Plain bricks and plates, as a share of `parts`.
    pub basic: f64,
    /// Parts first used in a set in 2010 or later, as a share of the parts the pack knows; null without a pack.
    pub newer: Option<f64>,
    /// Parts no set has used since 2010, as a share of the parts the pack knows; null without a pack.
    pub dated: Option<f64>,
    /// Width and length in studs (width the shorter), and height in plates.
    pub footprint: [f64; 3],
}

/// Whether a part, by its index name and category, shapes an outline or smooths a face.
pub fn shaping(name: &str, category: &str) -> bool {
    const CATEGORIES: &[&str] = &[
        "Slope",
        "Wedge",
        "Tile",
        "Bracket",
        "Hinge",
        "Bar",
        "Panel",
        "Arch",
        "Windscreen",
        "Cylinder",
        "Cone",
        "Dish",
    ];
    const WORDS: &[&str] = &[
        "Curved", "Inverted", "Round", "Wedge", "Bracket", "Hinge", "Clip", "Stud on", "Studs on", "Mudguard",
        "Macaroni", "Arch", "Grille", "Tile",
    ];
    CATEGORIES.contains(&category) || WORDS.iter().any(|w| name.contains(w))
}

/// Whether a part is a plain brick or plate: its name is its size alone ("Brick 1 x 6", "Plate 2 x 6", "Brick 1 x 2 x
/// 5").
pub fn basic(name: &str) -> bool {
    let rest = name
        .strip_prefix("Brick ")
        .or_else(|| name.strip_prefix("Plate "))
        .unwrap_or("");
    let dims: Vec<&str> = rest.split(" x ").collect();
    (2..=3).contains(&dims.len())
        && dims
            .iter()
            .all(|d| !d.is_empty() && d.chars().all(|c| c.is_ascii_digit()))
}

fn round2(x: f64) -> f64 {
    (x * 100.0).round() / 100.0
}

fn of_pack(k: usize, known: usize) -> f64 {
    if known == 0 {
        0.0
    } else {
        round2(k as f64 / known as f64)
    }
}

pub(super) fn measure(
    m: &Model,
    index: &Index,
    pack: Option<&PartsData>,
    options: &Options,
    ground: &[bool],
) -> Result<Style> {
    let known: Vec<usize> = (0..m.placed.len()).filter(|&i| m.kind(i).is_some()).collect();
    let n = known.len();
    let share = |k: usize| if n == 0 { 0.0 } else { round2(k as f64 / n as f64) };

    let studded: HashSet<&str> = options.studded.iter().map(String::as_str).collect();
    let mut exposed = 0;
    for c in &m.conns {
        let i = c.part;
        if ground[i] || studded.contains(m.placed[i].p.id.as_str()) || !is_up_stud(&c.c) {
            continue;
        }
        let base = c.c.pos;
        let tip = base + c.c.axis * c.c.len();
        if mated(m, i, base, tip) || covered(m, i, tip + UP * COVER) {
            continue;
        }
        exposed += 1;
    }

    let mut shaped = 0;
    let mut plain = 0;
    let mut dated = 0;
    let mut newer = 0;
    let mut in_pack = 0;
    let mut years_of = std::collections::HashMap::<&str, Option<[u16; 2]>>::new();
    for &i in &known {
        let k = m.kind(i).expect("known");
        if shaping(&k.name, &k.category) {
            shaped += 1;
        }
        if basic(&k.name) {
            plain += 1;
        }
        if let Some(pack) = pack {
            let part = m.placed[i].p.part.as_str();
            let years = match years_of.get(part) {
                Some(y) => *y,
                None => {
                    let y = pack.set_years(index, part)?;
                    years_of.insert(part, y);
                    y
                }
            };
            if let Some([first, last]) = years {
                in_pack += 1;
                if last < DATED_BEFORE {
                    dated += 1;
                }
                if first >= NEWER_FROM {
                    newer += 1;
                }
            }
        }
    }

    let (lo, hi) = m.boxes.iter().flatten().fold(
        (DVec3::splat(f64::INFINITY), DVec3::splat(f64::NEG_INFINITY)),
        |(lo, hi), b| (lo.min(b.min), hi.max(b.max)),
    );
    let footprint = if n == 0 || !lo.is_finite() {
        [0.0, 0.0, 0.0]
    } else {
        let (x, z) = ((hi.x - lo.x) / 20.0, (hi.z - lo.z) / 20.0);
        let r1 = |v: f64| (v * 10.0).round() / 10.0;
        [r1(x.min(z)), r1(x.max(z)), r1((hi.y - lo.y) / 8.0)]
    };

    Ok(Style {
        parts: n,
        exposed_studs: exposed,
        exposed_per_100: if n == 0 {
            0.0
        } else {
            (exposed as f64 * 1000.0 / n as f64).round() / 10.0
        },
        shaping: share(shaped),
        basic: share(plain),
        newer: pack.map(|_| of_pack(newer, in_pack)),
        dated: pack.map(|_| of_pack(dated, in_pack)),
        footprint,
    })
}

/// A male cylinder of a stud's size, running up from its base.
fn is_up_stud(c: &super::connectors::Connector) -> bool {
    c.kind == Kind::Cyl
        && c.gender == Gender::Male
        && c.axis.dot(UP) > 0.9
        && c.len() <= STUD_LEN
        && c.secs
            .first()
            .is_some_and(|s| (STUD_RADIUS.0..=STUD_RADIUS.1).contains(&s.radius))
}

/// Whether a connection of placement `i` seats on the stud from `base` to `tip`.
fn mated(m: &Model, i: usize, base: DVec3, tip: DVec3) -> bool {
    m.links
        .iter()
        .filter(|l| l.kind == Kind::Cyl && (l.a == i || l.b == i))
        .any(|l| distance_to_segment(l.at, base, tip) <= SEAT)
}

/// Whether another part's solid body holds the point `p` (just above a stud's tip).
fn covered(m: &Model, i: usize, p: DVec3) -> bool {
    (0..m.placed.len()).any(|j| {
        if j == i || !m.boxes[j].is_some_and(|b| b.min.cmple(p).all() && b.max.cmpge(p).all()) {
            return false;
        }
        let local = m.placed[j].m.inverse().transform_point3(p);
        m.proxies[j].iter().any(|b| {
            let (min, max) = (
                DVec3::new(b[0] as f64, b[1] as f64, b[2] as f64),
                DVec3::new(b[3] as f64, b[4] as f64, b[5] as f64),
            );
            min.cmple(local + 0.5).all() && max.cmpge(local - 0.5).all()
        })
    })
}

fn distance_to_segment(p: DVec3, a: DVec3, b: DVec3) -> f64 {
    let ab = b - a;
    let t = if ab.length_squared() < 1e-12 {
        0.0
    } else {
        ((p - a).dot(ab) / ab.length_squared()).clamp(0.0, 1.0)
    };
    (a + ab * t).distance(p)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn basic_is_a_plain_brick_or_plate_by_its_size_alone() {
        assert!(basic("Brick 1 x 6"));
        assert!(basic("Plate 2 x 6"));
        assert!(basic("Brick 1 x 2 x 5"));
        assert!(!basic("Brick 1 x 1 with Stud on 1 Side"));
        assert!(!basic("Plate 1 x 2 with Handle"));
        assert!(!basic("Brick 2 x 2 Round"));
        assert!(!basic("Tile 1 x 2"));
    }

    #[test]
    fn shaping_parts_by_category_and_name() {
        assert!(shaping("Slope Brick Curved 2 x 2 x 0.667", "Slope"));
        assert!(shaping("Tile 1 x 2 with Groove", "Tile"));
        assert!(shaping("Brick 1 x 1 with Stud on 1 Side", "Brick"));
        assert!(shaping("Bracket 1 x 2 - 1 x 2 Down", "Bracket"));
        assert!(!shaping("Brick 1 x 6", "Brick"));
        assert!(!shaping("Plate 2 x 6", "Plate"));
    }
}
