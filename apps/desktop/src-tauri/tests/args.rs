// SPDX-License-Identifier: AGPL-3.0-or-later
//! The app's command line: `Emmet [project]` and render mode's options, refused when they don't make sense.

use emmet_desktop::parse_args;

fn args(list: &[&str]) -> Result<emmet_desktop::Args, String> {
    parse_args(list.iter().map(|s| s.to_string()))
}

#[test]
fn render_mode_needs_a_known_view_and_an_out_file() {
    let a = args(&[
        "--render",
        "p",
        "--view",
        "top",
        "--size",
        "64",
        "--out",
        "x.png",
        "--highlight",
        "a,b",
    ])
    .unwrap();
    let r = a.render.unwrap();
    assert_eq!((r.view.as_str(), r.size, r.highlight.len()), ("top", 64, 2));
    assert!(
        args(&["--render", "p", "--view", "diagonal", "--out", "x.png"])
            .unwrap_err()
            .contains("no view")
    );
    assert!(args(&["--render", "p"]).unwrap_err().contains("--out"));
    assert!(args(&["--frobnicate"]).is_err());
}

#[test]
fn a_project_to_open_and_finders_launch_argument() {
    let a = args(&["-psn_0_12345", "some/project"]).unwrap();
    assert_eq!(a.open.as_deref(), Some(std::path::Path::new("some/project")));
    assert!(a.render.is_none());
}

#[test]
fn an_angle_and_a_photo_instead_of_a_view() {
    let r = args(&[
        "--render",
        "p",
        "--yaw",
        "30",
        "--pitch",
        "15",
        "--photo",
        "refs/a.jpg",
        "--out",
        "x.png",
    ])
    .unwrap()
    .render
    .unwrap();
    assert_eq!((r.yaw, r.pitch), (Some(30.0), Some(15.0)));
    assert_eq!(r.photo.as_deref(), Some(std::path::Path::new("refs/a.jpg")));
    let r = args(&["--render", "p", "--yaw", "-45", "--out", "x.png"])
        .unwrap()
        .render
        .unwrap();
    assert_eq!((r.yaw, r.pitch), (Some(-45.0), None));
    let refused = |list: &[&str], says: &str| {
        let e = args(list).unwrap_err();
        assert!(e.contains(says), "{list:?}: {e}");
    };
    refused(
        &["--render", "p", "--view", "top", "--yaw", "30", "--out", "x.png"],
        "not both",
    );
    refused(&["--render", "p", "--pitch", "91", "--out", "x.png"], "-90 to 90");
    refused(&["--render", "p", "--yaw", "abc", "--out", "x.png"], "--yaw");
    refused(&["--render", "p", "--yaw", "NaN", "--out", "x.png"], "--yaw");
    refused(&["--yaw", "30"], "go with --render");
    refused(&["--photo", "refs/a.jpg", "some/project"], "go with --render");
}
