import arc.files.Fi;
import arc.graphics.g2d.TextureAtlas.TextureAtlasData;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;

/** Independent check against the locally installed Arc reader. No texture uploads. */
public final class AtlasOracle {
    public static void main(String[] args) throws Exception {
        for (String path : args) {
            Fi file = new Fi(path);
            var atlas = new TextureAtlasData(file, file.parent(), false);
            var sha = MessageDigest.getInstance("SHA-256");
            for (var r : atlas.getRegions()) {
                var p = r.page;
                String row = String.join("|", p.textureFile.name(), "" + p.width, "" + p.height,
                    r.name, "" + r.left, "" + r.top, "" + r.width, "" + r.height,
                    "" + (int)r.offsetX, "" + (int)r.offsetY, "" + r.originalWidth,
                    "" + r.originalHeight, Arrays.toString(r.splits), Arrays.toString(r.pads));
                sha.update((row + "\n").getBytes(StandardCharsets.UTF_8));
            }
            System.out.println(atlas.getPages().size + " " + atlas.getRegions().size + " "
                + HexFormat.of().formatHex(sha.digest()));
        }
    }
}
