// SPDX-License-Identifier: AGPL-3.0-or-later
//! leftover_part (session E7): in a model adapted from an official one, a part still where the original had it whose
//! holding joint (a clip, hinge fingers, a generic connector, a pin, axle, or bar in a hole, or any joint of a
//! turntable) held a part the model no longer has, and which now holds nothing there:
//! a clip with nothing in it, a turntable with nothing on it ("random pieces", Barry on the first adaptation).
//!
//! The original's placements are every part of the official model's file (`Options::original`), not only the model the
//! project started from: a car's clips hold the tools its set places beside it. A part matches its original
//! when it's the same part at the same place and turn, within a little play; a part that moved, or whose partner moved
//! with it into another joint, isn't a leftover.

use std::collections::{BTreeMap, HashMap};

use glam::DMat4;

use super::connectors::Kind;
use super::graph::Connection;
use super::{Model, Raw, Rule, dsl_point};

/// How far a part may be from its original place, in LDU, and still be it.
const PLAY: f64 = 1.0;
/// How far apart two seats may be and be the same joint.
const SEAT: f64 = 2.0;

/// A joint that holds something by more than friction on studs: a clip, hinge fingers, an odd connector, or a pin, axle,
/// or bar in a hole. A stud is not one, except on a turntable, which holds what's on it by its top's studs.
fn holds(c: &Connection, turntable: bool) -> bool {
    matches!(c.kind, Kind::Clip | Kind::Finger | Kind::Gen) || c.shaft.is_some() || turntable
}

fn same_place(a: &DMat4, b: &DMat4) -> bool {
    let (a, b) = (a.to_cols_array(), b.to_cols_array());
    (12..15).all(|i| (a[i] - b[i]).abs() <= PLAY) && (0..12).all(|i| (a[i] - b[i]).abs() <= 0.01)
}

/// Each original placement's match in the model, if any: the same part at the same place and turn.
fn matches(model: &Model, original: &Model) -> HashMap<usize, usize> {
    let key = |m: &DMat4| {
        let t = m.w_axis;
        (
            (t.x / 10.0).round() as i64,
            (t.y / 10.0).round() as i64,
            (t.z / 10.0).round() as i64,
        )
    };
    let mut cells: HashMap<(i64, i64, i64), Vec<usize>> = HashMap::new();
    for (i, q) in model.placed.iter().enumerate() {
        cells.entry(key(&q.m)).or_default().push(i);
    }
    let mut taken = vec![false; model.placed.len()];
    let mut out = HashMap::new();
    for (j, o) in original.placed.iter().enumerate() {
        let (x, y, z) = key(&o.m);
        let found = (-1..=1)
            .flat_map(|dx| (-1..=1).flat_map(move |dy| (-1..=1).map(move |dz| (x + dx, y + dy, z + dz))))
            .filter_map(|c| cells.get(&c))
            .flatten()
            .copied()
            .find(|&i| !taken[i] && model.placed[i].p.part == o.p.part && same_place(&model.placed[i].m, &o.m));
        if let Some(i) = found {
            taken[i] = true;
            out.insert(j, i);
        }
    }
    out
}

fn name(m: &Model, i: usize) -> String {
    m.placed[i]
        .info
        .as_ref()
        .map_or_else(|| m.placed[i].p.part.clone(), |info| info.part.name.clone())
}

fn turntable(m: &Model, i: usize) -> bool {
    m.kind(i).is_some_and(|k| k.name.contains("Turntable"))
}

pub(super) fn findings(model: &Model, original: &Model) -> Vec<Raw> {
    let found = matches(model, original);
    // Each kept part's holding joints in the original whose other part is gone: (kept part in the model) → (the seat,
    // what it held).
    let mut lost: BTreeMap<usize, Vec<(glam::DVec3, String)>> = BTreeMap::new();
    for c in &original.links {
        for (keep, gone) in [(c.a, c.b), (c.b, c.a)] {
            let (Some(&i), None) = (found.get(&keep), found.get(&gone)) else {
                continue;
            };
            if holds(c, turntable(original, keep)) {
                lost.entry(i).or_default().push((c.at, name(original, gone)));
            }
        }
    }
    let mut out = Vec::new();
    for (i, seats) in lost {
        // Still holding something at that seat (its partner moved, or a new part took its place): not a leftover.
        let empty: Vec<&(glam::DVec3, String)> = seats
            .iter()
            .filter(|(at, _)| {
                !model
                    .links
                    .iter()
                    .any(|c| (c.a == i || c.b == i) && holds(c, turntable(model, i)) && c.at.distance(*at) <= SEAT)
            })
            .collect();
        let Some((at, _)) = empty.first() else { continue };
        let mut held: Vec<String> = empty.iter().map(|(_, n)| n.clone()).collect();
        held.sort();
        held.dedup();
        let id = &model.placed[i].p.id;
        out.push(Raw::new(
            Rule::LeftoverPart,
            vec![i],
            dsl_point(*at),
            format!(
                "{id} ({}) held {} in the official model, which this model doesn't have: now it holds nothing there.",
                name(model, i),
                held.join(", ")
            ),
            "Take it off, or give it something to hold as the original did; a part with nothing in it reads as a \
             random piece."
                .into(),
        ));
    }
    out
}
