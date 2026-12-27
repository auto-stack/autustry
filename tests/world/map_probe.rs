//! PLAN-002 V01. Expectations are independent of the map generator.
use agp::render2d::{tilemap_v2::v2_chunk_of, TileMapV2};
use std::{env, path::Path};

fn main() {
    let project = env::args_os().nth(1).expect("usage: map_probe <project>");
    let map = TileMapV2::load(Path::new(&project), "world.tilemap.json").expect("load world");
    let ground = map.layer_index("ground").expect("ground layer");
    let ore = map.layer_index("ore").expect("ore layer");
    assert_eq!(map.layers()[ground].chunk_count(), 9);
    assert_eq!(map.layers()[ore].chunk_count(), 2);

    let mut checked = 0;
    // Include one ring of empty cells outside the half-open map bounds.
    for y in -3..=18 {
        for x in -3..=18 {
            let expected_ground = match (x, y) {
                (3, 3) => None,
                (5, 5) => Some(8),
                (-2..=17, -2..=17) => Some(9),
                _ => None,
            };
            let expected_ore = match (x, y) {
                (-2, -2) | (16, 0) => Some(22),
                _ => None,
            };
            let tile = |layer| map.get_tile(layer, x, y).map(|cell| cell.tile_id);
            assert_eq!(tile(ground), expected_ground, "ground at ({x},{y})");
            assert_eq!(tile(ore), expected_ore, "ore at ({x},{y})");

            let [cx, cy] = map.cell_to_world(x, y, 0.0);
            let (left, top) = (x as f32, y as f32);
            assert_eq!([cx, cy], [left + 0.5, top + 0.5]);
            assert_eq!(map.world_to_cell(cx, cy, 0.0), [x, y]);
            assert_eq!(map.world_to_cell(left, top, 0.0), [x, y]);
            assert_eq!(map.world_to_cell(left - 0.125, cy, 0.0), [x - 1, y]);
            assert_eq!(map.world_to_cell(cx, top - 0.125, 0.0), [x, y - 1]);
            checked += 1;
        }
    }

    // The same 2x2 footprint straddles four chunks on either side of zero.
    for (a, c) in [(-1, -1), (15, 0)] {
        let b = a + 1;
        assert_eq!(v2_chunk_of([a, a]), ((c, c), [15, 15]));
        assert_eq!(v2_chunk_of([b, a]), ((c + 1, c), [0, 15]));
        assert_eq!(v2_chunk_of([a, b]), ((c, c + 1), [15, 0]));
        assert_eq!(v2_chunk_of([b, b]), ((c + 1, c + 1), [0, 0]));
    }
    println!("AGE TileMapV2 cells={checked} layers=2 four_chunk_footprints=2");
}
