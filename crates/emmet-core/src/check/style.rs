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
//!   pack: how much of the build is the parts current sets are made of.
//! - The dated share: parts last used in a set in 2010 or earlier, from the pack.
//!   Both are unknown (null) without a pack, when the pack knows none of the parts, or when the pack can't be read: a
//!   style measure never fails the validation it rides in.
//! - The footprint: the model's width and length in studs (width the shorter) and its height in plates, over the
//!   parts the index knows.

use std::collections::HashSet;

use glam::DVec3;
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use super::connectors::{Gender, Kind};
use super::{Model, Options};
use crate::index::Index;
use crate::parts_data::PartsData;

/// A part whose last set year is before this is dated (last used in 2010 or earlier).
pub const DATED_BEFORE: u16 = 2011;
/// A part whose first set year is this or later is newer.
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
    /// Parts first used in a set in 2010 or later, as a share of the parts the pack knows; null when unknown (no
    /// pack, a pack that knows none of the parts, or one that can't be read).
    pub newer: Option<f64>,
    /// Parts last used in a set in 2010 or earlier, as a share of the parts the pack knows; null when unknown.
    pub dated: Option<f64>,
    pub footprint: Footprint,
}

/// The model's size over the parts the index knows, to one decimal.
#[derive(Debug, Clone, Copy, PartialEq, Default, Serialize, Deserialize, JsonSchema)]
pub struct Footprint {
    /// The shorter side, in studs.
    pub width: f64,
    /// The longer side, in studs.
    pub length: f64,
    /// In plates.
    pub height: f64,
}

/// Whether a part with these first and last set years is newer, and whether it's dated.
pub fn years_class([first, last]: [u16; 2]) -> (bool, bool) {
    (first >= NEWER_FROM, last < DATED_BEFORE)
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

/// A share of the parts the pack knows: unknown when it knows none.
fn of_pack(k: usize, known: usize) -> Option<f64> {
    (known > 0).then(|| round2(k as f64 / known as f64))
}

pub(super) fn measure(m: &Model, index: &Index, pack: Option<&PartsData>, options: &Options, ground: &[bool]) -> Style {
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
    // A pack that can't be read makes the newer and dated shares unknown, never the validation an error.
    let mut pack = pack;
    for &i in &known {
        let k = m.kind(i).expect("known");
        if shaping(&k.name, &k.category) {
            shaped += 1;
        }
        if basic(&k.name) {
            plain += 1;
        }
        if let Some(p) = pack {
            let part = m.placed[i].p.part.as_str();
            let years = match years_of.get(part) {
                Some(y) => *y,
                None => match p.set_years(index, part) {
                    Ok(y) => {
                        years_of.insert(part, y);
                        y
                    }
                    Err(_) => {
                        pack = None;
                        continue;
                    }
                },
            };
            if let Some(y) = years {
                in_pack += 1;
                let (is_newer, is_dated) = years_class(y);
                newer += usize::from(is_newer);
                dated += usize::from(is_dated);
            }
        }
    }

    let (lo, hi) = known.iter().filter_map(|&i| m.boxes[i].as_ref()).fold(
        (DVec3::splat(f64::INFINITY), DVec3::splat(f64::NEG_INFINITY)),
        |(lo, hi), b| (lo.min(b.min), hi.max(b.max)),
    );
    let footprint = if !lo.is_finite() {
        Footprint::default()
    } else {
        let (x, z) = ((hi.x - lo.x) / 20.0, (hi.z - lo.z) / 20.0);
        let r1 = |v: f64| (v * 10.0).round() / 10.0;
        Footprint {
            width: r1(x.min(z)),
            length: r1(x.max(z)),
            height: r1((hi.y - lo.y) / 8.0),
        }
    };

    Style {
        parts: n,
        exposed_studs: exposed,
        exposed_per_100: if n == 0 {
            0.0
        } else {
            (exposed as f64 * 1000.0 / n as f64).round() / 10.0
        },
        shaping: share(shaped),
        basic: share(plain),
        newer: pack.and_then(|_| of_pack(newer, in_pack)),
        dated: pack.and_then(|_| of_pack(dated, in_pack)),
        footprint,
    }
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
    fn newer_and_dated_by_their_boundary_years() {
        assert_eq!(years_class([2010, 2026]), (true, false), "first in 2010 is newer");
        assert_eq!(years_class([2009, 2026]), (false, false));
        assert_eq!(years_class([1990, 2010]), (false, true), "last in 2010 is dated");
        assert_eq!(years_class([1990, 2011]), (false, false));
        assert_eq!(of_pack(0, 0), None, "a pack that knows no part says nothing");
        assert_eq!(of_pack(1, 3), Some(0.33));
    }

    #[test]
    fn a_stud_counts_only_facing_up() {
        use crate::check::connectors::parse_one;
        let stud = "!LDCAD SNAP_CYL [gender=M] [caps=one] [secs=R 6 4] [pos=0 0 0]";
        assert!(is_up_stud(&parse_one(stud)), "an LDraw stud runs up (−Y)");
        let down = "!LDCAD SNAP_CYL [gender=M] [caps=one] [secs=R 6 4] [pos=0 0 0] [ori=1 0 0 0 -1 0 0 0 -1]";
        assert!(!is_up_stud(&parse_one(down)), "a part upside down shows no stud");
        let anti = "!LDCAD SNAP_CYL [gender=F] [caps=one] [secs=R 6 4] [pos=0 0 0]";
        assert!(!is_up_stud(&parse_one(anti)));
        let axle = "!LDCAD SNAP_CYL [gender=M] [caps=one] [secs=R 6 40] [pos=0 0 0]";
        assert!(!is_up_stud(&parse_one(axle)), "longer than a stud");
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
