import arc.math.Mathf;
import arc.math.geom.Point2;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;

/**
 * Independent check of Arc's deterministic terrain variant and 2x2 wall seeds
 * over The Onset player core window (file X 259..=294, Y 97..=118).
 */
public final class TerrainOracle {
    public static void main(String[] args) throws Exception {
        int x0 = 259, y0 = 97, x1 = 294, y1 = 118;
        var sha = MessageDigest.getInstance("SHA-256");
        for (int y = y0; y <= y1; y++) {
            for (int x = x0; x <= x1; x++) {
                int packed = Point2.pack(x, y);
                int v2 = Mathf.randomSeed(packed, 0, 1);
                int v3 = Mathf.randomSeed(packed, 0, 2);
                int rx = x / 2 * 2;
                int ry = y / 2 * 2;
                int rpacked = Point2.pack(rx, ry);
                boolean large = Mathf.randomSeed(rpacked) < 0.5f;
                int largeBits = Float.floatToRawIntBits(Mathf.randomSeed(rpacked));
                String row = x + "," + y + "|" + packed + "|" + v2 + "|" + v3
                    + "|" + rx + "," + ry + "|" + (large ? 1 : 0) + "|" + Integer.toHexString(largeBits) + "\n";
                sha.update(row.getBytes(StandardCharsets.UTF_8));
            }
        }
        // Print explicit sample rows for readability and a frozen SHA-256 over all 792 cells.
        int sx = 290, sy = 105;
        int sp = Point2.pack(sx, sy);
        int wx = 290 / 2 * 2, wy = 104 / 2 * 2;
        System.out.println("cells=" + ((x1 - x0 + 1) * (y1 - y0 + 1)));
        System.out.println("sha256=" + HexFormat.of().formatHex(sha.digest()));
        System.out.println("sample_290_105=v2:" + Mathf.randomSeed(sp, 0, 1)
            + ",v3:" + Mathf.randomSeed(sp, 0, 2)
            + ",large290_104:" + (Mathf.randomSeed(Point2.pack(wx, wy)) < 0.5f ? 1 : 0));
        System.out.println("sample_276_107=v3:" + Mathf.randomSeed(Point2.pack(276, 107), 0, 2));
        System.out.println("sample_289_116=v2:" + Mathf.randomSeed(Point2.pack(289, 116), 0, 1));
    }
}
