import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;

import net.minecraft.SharedConstants;
import net.minecraft.nbt.*;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.storage.RegionFileStorage;
import net.minecraft.world.level.chunk.storage.RegionStorageInfo;

/**
 * T-022 terrain backend for big areas (server STOPPED), chunk by chunk.
 *   Terrain scan  <world> <x1> <z1> <x2> <z2> <out.bin>   per column: ground (trees, plants, water ignored), top (first non-air), water top, flags
 *   (flowing water counts as air: it spreads while chunks tick, differently on every build from scratch)
 *   Terrain apply <world> <grid.bin>                      rewrites the columns of the grid that have a height (others untouched)
 * scan file: "LETS" + int x0 z0 w h, then int16 ground[w*h], int16 top[w*h], int16 water[w*h], uint8 flags[w*h]
 *   (index (z-z0)*w + (x-x0); -32768 = none / chunk missing; flags 1 log above ground, 2 leaves, 4 water, 8 lava, 16 chunk missing)
 * grid file: "LETA" + int x0 z0 w h, then int16 H[w*h] (-32768 = keep), int16 floor[w*h] (columns are rewritten from floor up),
 *   int16 water[w*h] (water fill H+1..water; -32768 none), uint8 surf[w*h], uint8 rock[w*h], uint8 aux[w*h]
 *   Terrain wintercheck <world> <mask.bin>                T-054: what the winter must have left, counted (tools/build/r3_check.py), writes nothing
 *   Terrain snow <world> <mask.bin> [seal.txt]            T-054: the northern winter over the columns of the mask, see snow()
 *   Terrain look <world> <rays.txt>                       T-054: a line "x y z x y z" a ray; answers "L <number> <the first block in the way or ->"
 * Columns are rewritten from floor to the build limit: rock style below, surface style on top, air above (or water). Only the touched
 * columns lose block entities, block ticks and entities (from floor up): what stands next to them stays. Light and heightmaps are
 * dropped for touched chunks, the server rebuilds them.
 */
public class Terrain {
    static final int MINY = -64, MAXY = 319, NONE = -32768;
    static final Map<String, Tag> TAGS = new HashMap<>();
    static Tag T(String n) { return TAGS.computeIfAbsent(n, k -> {
        if (!k.contains("[")) return StringTag.valueOf("minecraft:" + k);
        String id = k.substring(0, k.indexOf('[')); CompoundTag c = new CompoundTag(); c.putString("id", "minecraft:" + id); CompoundTag p = new CompoundTag();
        for (String kv : k.substring(k.indexOf('[') + 1, k.length() - 1).split(",")) { String[] a = kv.split("="); p.putString(a[0], a[1]); }
        c.put("properties", p); return c; }); }
    static String nameOf(Tag t) {
        if (t instanceof StringTag s) return s.value().replace("minecraft:", "");
        CompoundTag c = (CompoundTag) t; return c.getString("id").orElseGet(() -> c.getStringOr("", "minecraft:air")).replace("minecraft:", "");
    }
    static final Tag AIR = StringTag.valueOf("minecraft:air");
    /** flowing water (level 1..15): it spreads while the pregenerated chunks tick, so two builds from scratch see it differently
     *  (review T-025, point 6); the scan counts it as air */
    static boolean flowing(Tag t) {
        if (!(t instanceof CompoundTag c)) return false;
        String lv = c.getCompound("properties").map(p -> p.getStringOr("level", "0")).orElse("0");
        return !lv.equals("0");
    }

    static boolean wetBarrier(Tag t) {
        return t instanceof CompoundTag c && nameOf(t).equals("barrier") && c.getCompound("properties").map(p -> p.getStringOr("waterlogged", "false")).orElse("false").equals("true");
    }

    static Tag[] decode(CompoundTag sec) {
        Tag[] out = new Tag[4096]; CompoundTag bs = sec.getCompoundOrEmpty("block_states"); ListTag pal = bs.getListOrEmpty("palette");
        if (pal.isEmpty()) { Arrays.fill(out, AIR); return out; }
        long[] data = bs.getLongArray("data").orElse(null);
        if (data == null || pal.size() == 1) { Arrays.fill(out, pal.get(0)); return out; }
        int bits = Math.max(4, 32 - Integer.numberOfLeadingZeros(pal.size() - 1)), per = 64 / bits; long mask = (1L << bits) - 1;
        for (int i = 0; i < 4096; i++) out[i] = pal.get((int) ((data[i / per] >>> ((i % per) * bits)) & mask));
        return out;
    }
    static void encode(CompoundTag sec, Tag[] blocks) {
        LinkedHashMap<String, Integer> pm = new LinkedHashMap<>(); ListTag pal = new ListTag(); int[] idx = new int[4096];
        for (int i = 0; i < 4096; i++) { String k = blocks[i].toString(); Integer p = pm.get(k); if (p == null) { p = pm.size(); pm.put(k, p); pal.add(blocks[i]); } idx[i] = p; }
        CompoundTag bs = new CompoundTag(); bs.put("palette", pal);
        if (pal.size() > 1) { int bits = Math.max(4, 32 - Integer.numberOfLeadingZeros(pal.size() - 1)), per = 64 / bits; long[] d = new long[(4096 + per - 1) / per];
            for (int i = 0; i < 4096; i++) d[i / per] |= ((long) idx[i]) << ((i % per) * bits); bs.put("data", new LongArrayTag(d)); }
        sec.put("block_states", bs); sec.remove("SkyLight"); sec.remove("BlockLight");
    }

    // ---------- classification for scans ----------
    static final Set<String> SKIP = new HashSet<>(Arrays.asList("air", "cave_air", "void_air", "barrier", "water", "lava", "short_grass", "tall_grass", "fern", "large_fern", "snow", "vine",
        "dead_bush", "bush", "leaf_litter", "wildflowers", "sugar_cane", "seagrass", "tall_seagrass", "kelp", "kelp_plant", "sweet_berry_bush", "firefly_bush", "short_dry_grass",
        "tall_dry_grass", "pumpkin", "moss_carpet", "pale_moss_carpet", "pale_hanging_moss", "bamboo", "cactus", "cocoa", "lily_pad", "glow_lichen", "hanging_roots", "red_bush",
        "big_dripleaf", "big_dripleaf_stem", "small_dripleaf", "brown_mushroom_block", "red_mushroom_block", "mushroom_stem", "bee_nest", "creaking_heart", "resin_clump", "pointed_dripstone"));
    static int kind(String n) { // 0 ground, 1 skip (plant/air), 2 log, 3 leaves, 4 water, 5 lava
        if (n.equals("water") || n.equals("bubble_column") || n.equals("ice")) return 4;   // ice: water that froze while the chunks ticked (review T-025, 6)
        if (n.equals("lava")) return 5;
        if (n.endsWith("leaves")) return 3;
        if (n.endsWith("_log") || n.endsWith("_wood") || n.endsWith("_stem") || n.endsWith("_hyphae") || n.contains("mangrove_roots")) return 2;
        if (SKIP.contains(n) || n.contains("flower") || n.contains("tulip") || n.contains("mushroom") || n.endsWith("sapling") || n.equals("poppy") || n.equals("dandelion")
            || n.contains("orchid") || n.contains("allium") || n.contains("bluet") || n.contains("daisy") || n.contains("lily") || n.contains("rose") || n.equals("lilac")
            || n.equals("peony") || n.contains("cornflower") || n.contains("dripleaf") || n.contains("eyeblossom") || n.contains("petals") || n.contains("bush") || n.contains("carpet")) return 1;
        return 0;
    }

    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
        switch (a[0]) {
            case "scan" -> scan(Paths.get(a[1]), Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]), Integer.parseInt(a[5]), Paths.get(a[6]));
            case "apply" -> apply(Paths.get(a[1]), Paths.get(a[2]));
            case "snow" -> snow(Paths.get(a[1]), Paths.get(a[2]), a.length > 3 ? Paths.get(a[3]) : null);
            case "wintercheck" -> winterCheck(Paths.get(a[1]), Paths.get(a[2]));
            case "look" -> look(Paths.get(a[1]), Paths.get(a[2]));
            default -> throw new IllegalArgumentException(a[0]);
        }
    }
    static RegionFileStorage open(Path world, String kind) throws IOException {
        Path d = world.resolve("dimensions/minecraft/overworld/" + (kind.equals("chunk") ? "region" : kind));
        return new RegionFileStorage(new RegionStorageInfo("world", Level.OVERWORLD, kind), d, false);
    }
    static Tag[][] sections(CompoundTag ch, Map<Integer, Integer> yToIdx) {
        ListTag secs = ch.getListOrEmpty("sections"); Tag[][] out = new Tag[24][];
        for (int i = 0; i < secs.size(); i++) { int y = secs.getCompoundOrEmpty(i).getByteOr("Y", (byte) 0); if (y >= -4 && y < 20) { yToIdx.put(y, i); } }
        for (int s = 0; s < 24; s++) { Integer i = yToIdx.get(s - 4); if (i == null) { out[s] = new Tag[4096]; Arrays.fill(out[s], AIR); } else out[s] = decode(secs.getCompoundOrEmpty(i)); }
        return out;
    }
    static Tag at(Tag[][] b, int lx, int y, int lz) { return b[(y - MINY) >> 4][(((y - MINY) & 15) << 8) | (lz << 4) | lx]; }
    static void put(Tag[][] b, int lx, int y, int lz, Tag t) { b[(y - MINY) >> 4][(((y - MINY) & 15) << 8) | (lz << 4) | lx] = t; }

    static void scan(Path world, int x1, int z1, int x2, int z2, Path out) throws Exception {
        int w = x2 - x1 + 1, h = z2 - z1 + 1, n = w * h; short[] g = new short[n], top = new short[n], wat = new short[n]; byte[] fl = new byte[n];
        Arrays.fill(g, (short) NONE); Arrays.fill(top, (short) NONE); Arrays.fill(wat, (short) NONE);
        long t0 = System.currentTimeMillis(); int missing = 0;
        try (RegionFileStorage st = open(world, "chunk")) {
            for (int cz = Math.floorDiv(z1, 16); cz <= Math.floorDiv(z2, 16); cz++) for (int cx = Math.floorDiv(x1, 16); cx <= Math.floorDiv(x2, 16); cx++) {
                CompoundTag ch = st.read(new ChunkPos(cx, cz));
                boolean full = ch != null && ch.getStringOr("Status", "").endsWith("full");
                Tag[][] b = full ? sections(ch, new HashMap<>()) : null; if (!full) missing++;
                for (int lz = 0; lz < 16; lz++) for (int lx = 0; lx < 16; lx++) {
                    int x = cx * 16 + lx, z = cz * 16 + lz; if (x < x1 || x > x2 || z < z1 || z > z2) continue;
                    int i = (z - z1) * w + (x - x1);
                    if (b == null) { fl[i] = 16; continue; }
                    int f = 0;
                    for (int y = MAXY; y >= MINY; y--) {
                        Tag bt = at(b, lx, y, lz); int k = kind(nameOf(bt));
                        if (k == 4 && flowing(bt)) k = 1;
                        if (k == 1 && wetBarrier(bt)) k = 4;      // T-041: the sea in the plane of a border (tools/borders.sh)
                        if (k != 1 && top[i] == NONE) top[i] = (short) y;
                        if (k == 4) { if (wat[i] == NONE) wat[i] = (short) y; f |= 4; }
                        else if (k == 5) f |= 8;
                        else if (k == 2) f |= 1;
                        else if (k == 3) f |= 2;
                        else if (k == 0) { g[i] = (short) y; break; }
                    }
                    fl[i] = (byte) f;
                }
            }
        }
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(out), 1 << 20))) {
            ByteBuffer hd = ByteBuffer.allocate(20).order(ByteOrder.LITTLE_ENDIAN); hd.put("LETS".getBytes()); hd.putInt(x1).putInt(z1).putInt(w).putInt(h); o.write(hd.array());
            ByteBuffer bb = ByteBuffer.allocate(n * 2).order(ByteOrder.LITTLE_ENDIAN);
            for (short[] arr : new short[][]{g, top, wat}) { bb.clear(); for (short s : arr) bb.putShort(s); o.write(bb.array()); }
            o.write(fl);
        }
        System.out.printf("scan: %dx%d columns, %d chunks missing or unfinished, %.1fs -> %s%n", w, h, missing, (System.currentTimeMillis() - t0) / 1000.0, out);
    }

    // ---------- column composition ----------
    static double hash(int x, int y, int z, int salt) {
        long n = x * 374761393L + y * 1442695040888963407L + z * 668265263L + salt * 2654435761L; n = (n ^ (n >>> 13)) * 1274126177L; n ^= n >>> 16;
        return ((n & 0xffffff) / (double) 0x1000000);
    }
    static double vnoise(double x, double z, int salt) {
        int xi = (int) Math.floor(x), zi = (int) Math.floor(z); double fx = x - xi, fz = z - zi;
        fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz);
        double a = hash(xi, 0, zi, salt), b = hash(xi + 1, 0, zi, salt), c = hash(xi, 0, zi + 1, salt), d = hash(xi + 1, 0, zi + 1, salt);
        return (a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz;
    }
    static Tag pick(int x, int y, int z, int salt, Object... wb) { // weights then names: 40,"stone",20,"tuff"...
        double tot = 0; for (int i = 0; i < wb.length; i += 2) tot += ((Number) wb[i]).doubleValue();
        double r = hash(x, y, z, salt) * tot, acc = 0;
        for (int i = 0; i < wb.length; i += 2) { acc += ((Number) wb[i]).doubleValue(); if (r <= acc) return T((String) wb[i + 1]); }
        return T((String) wb[wb.length - 1]);
    }
    /** rock styles: 0 plain stone, 1 west ridge strata, 2 charred east ridge, 3 rift wall (Dol side, dark), 4 rift wall (south: red clay, sandstone),
     *  5 north ridge (light strata), 6 wall body south half, 7 wall body north half, 8 deepslate dark (rift floor), 9 castle rock (T-028) */
    static Tag rock(int style, int x, int y, int z) {
        double band = (y + vnoise(x / 23.0, z / 23.0, 51) * 7) / 4.0; int b = Math.floorMod((int) Math.floor(band + hash(x / 7, 0, z / 7, 52) * 0.8), 6);
        switch (style) {
            case 1: return switch (b) { case 0, 3 -> T("stone"); case 1 -> T("andesite"); case 2, 5 -> T("tuff"); default -> pick(x, y, z, 3, 3, "stone", 2, "cobblestone", 1, "andesite"); };
            case 2: return switch (b) { case 0, 3 -> T("basalt[axis=y]"); case 1 -> T("blackstone"); case 2 -> T("tuff"); case 4 -> T("smooth_basalt"); default -> pick(x, y, z, 4, 3, "blackstone", 2, "basalt[axis=y]", 1, "tuff"); };
            case 3: return switch (b) { case 0, 3 -> T("deepslate[axis=y]"); case 1 -> T("tuff"); case 2 -> T("cobbled_deepslate"); case 4 -> T("smooth_basalt"); default -> pick(x, y, z, 5, 3, "deepslate[axis=y]", 2, "tuff", 1, "andesite"); };
            case 4: { int bb = Math.floorMod(Math.floorDiv(y, 3), 7);   // horizontal strata (HQ review T-022, 5); same as rift_rock() in r1.py
                return switch (bb) { case 0 -> T("red_terracotta"); case 1 -> T("terracotta"); case 2 -> T("red_sandstone"); case 3 -> T("orange_terracotta"); case 4 -> T("sandstone"); case 5 -> T("brown_terracotta"); default -> T("red_sandstone"); }; }
            case 5: return switch (b) { case 0, 3 -> T("stone"); case 1 -> T("andesite"); case 2 -> T("tuff"); case 4 -> T("calcite"); default -> T("stone"); };
            case 8: return pick(x, y, z, 8, 5, "deepslate[axis=y]", 2, "tuff", 2, "cobbled_deepslate");
            case 9: return castleRock(x, y, z, 1000);   // T-028 castle rock (card palette), see castleRock
            case 10: return T(vnoise3(x, y * 1.6, z, 5.0, 111) > 0.62 ? "blue_ice" : "packed_ice");      // T-054 glacier ice
            case 11: return northRock(x, y, z);                                                        // T-054 rock of the White Silence
            case 12: { double q = vnoise3(x, y * 0.7, z, 5.5, 112); return q > 0.66 ? T("packed_ice") : q > 0.62 ? T("blue_ice") : northRock(x, y, z); }   // T-054 the same rock with ice in its cracks
            default: return y < 0 - (int) (hash(x >> 1, 0, z >> 1, 7) * 6) ? T("deepslate[axis=y]") : T("stone");
        }
    }

    /** smooth 3-D value noise in [0, 1] (smoothstep between lattice points `cell` blocks apart) */
    static double vnoise3(double x, double y, double z, double cell, int salt) {
        double fx = x / cell, fy = y / cell, fz = z / cell; int xi = (int) Math.floor(fx), yi = (int) Math.floor(fy), zi = (int) Math.floor(fz);
        double tx = fx - xi, ty = fy - yi, tz = fz - zi; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); tz = tz * tz * (3 - 2 * tz);
        double acc = 0;
        for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) for (int c = 0; c < 2; c++)
            acc += hash(xi + a, yi + b, zi + c, salt) * (a == 1 ? tx : 1 - tx) * (b == 1 ? ty : 1 - ty) * (c == 1 ? tz : 1 - tz);
        return acc;
    }
    /** T-028 castle rock (HQ review T-028, 1): horizontal strata 2..4 thick (stone / tuff / cobbled deepslate 4:2:1, the band line wobbles
     *  a little), andesite in patches 2..5 blocks (3-D noise, ~20 %), moss in patches, thicker towards the top of the column (H = its top;
     *  1000 = unknown). The same function is ported to tools/build/castle_build.py (rock_at) for the overhangs. Card shares: stone 40,
     *  tuff 20, andesite 20, cobbled deepslate 10, moss 10. */
    static final String[] STRATA = {"stone", "stone", "tuff", "stone", "cobbled_deepslate", "stone", "tuff"};
    static Tag castleRock(int x, int y, int z, int H) {
        double d = H - y;
        double mo = vnoise3(x, y, z, 2.6, 92);
        double thr = 0.735 - 0.15 * Math.max(0, 1 - d / 10.0);        // ~5 % of a deep face, ~25 % at its top
        if (mo > thr) return hash(x, y, z, 93) < 0.6 ? T("moss_block") : T("mossy_cobblestone");
        if (vnoise3(x + 31, y, z - 17, 3.4, 94) > 0.63) return T("andesite");
        double band = y + vnoise(x / 17.0, z / 17.0, 95) * 3 + vnoise(x / 6.0, z / 6.0, 96) * 1.2;
        int k = (int) Math.floor(band / 3.0);
        return T(STRATA[Math.floorMod(k, STRATA.length)]);
    }
    /** the top of the castle rock: stone with patches of moss and grass (2-D noise patches 3..6 across), dirt under the grass */
    static Tag castleTop(int x, int y, int z, int depth, int H) {
        double n = vnoise(x / 4.3, z / 4.3, 97) * 0.7 + vnoise(x / 1.9, z / 1.9, 98) * 0.3;
        String top = n < 0.40 ? (vnoise(x / 2.5, z / 2.5, 99) < 0.6 ? "stone" : "andesite") : n < 0.62 ? "moss_block" : "grass_block[snowy=false]";
        if (depth == 0) return T(top);
        if (depth == 1) return top.startsWith("grass") ? T("dirt") : top.equals("moss_block") ? T("moss_block") : null;
        return null;
    }
    /** T-054: stone with patches of andesite, tuff and calcite (3-D noise, patches 4..9 across, flattened into broken strata) */
    static Tag northRock(int x, int y, int z) {
        double a = vnoise3(x, y * 1.8, z, 8.0, 113) * 0.7 + vnoise3(x, y, z, 3.0, 114) * 0.3, b = vnoise3(x + 57, y * 2.2, z - 91, 9.0, 115) * 0.7 + vnoise3(x, y, z, 2.6, 116) * 0.3;
        if (y < 0) return T("deepslate[axis=y]");
        return T(a > 0.60 ? "andesite" : a < 0.36 ? "tuff" : b > 0.66 ? "calcite" : "stone");
    }
    /** surface styles (top `depth` blocks): returns null = keep rock */
    static Tag surf(int style, int x, int y, int z, int depth, int H) {
        switch (style) {
            case 1: return depth == 0 ? T("grass_block[snowy=false]") : depth < 4 ? T("dirt") : null;
            case 2: return depth == 0 ? pick(x, y, z, 21, 5, "grass_block[snowy=false]", 3, "podzol[snowy=false]", 2, "coarse_dirt") : depth < 4 ? T("dirt") : null;
            case 3: return depth == 0 ? pick(x, y, z, 22, 4, "coarse_dirt", 3, "podzol[snowy=false]", 2, "grass_block[snowy=false]", 1, "gravel") : depth < 3 ? T("dirt") : null;
            case 4: return depth < 2 ? T("snow_block") : null;
            case 5: return depth == 0 ? pick(x, y, z, 23, 5, "gravel", 3, "coarse_dirt", 2, "sand", 1, "cobblestone") : depth < 3 ? pick(x, y, z, 24, 3, "gravel", 1, "dirt") : null;
            case 6: return depth == 0 ? pick(x, y, z, 25, 6, "moss_block", 4, "grass_block[snowy=false]") : depth < 3 ? T("dirt") : null;
            case 7: return depth == 0 ? pick(x, y, z, 26, 5, "coarse_dirt", 3, "gravel", 2, "stone") : depth < 3 ? T("dirt") : null;   // flat ground of a platform (Black Post)
            case 8: return depth == 0 ? pick(x, y, z, 27, 5, "coarse_dirt", 3, "podzol[snowy=false]", 2, "blackstone", 1, "gravel") : depth < 3 ? T("coarse_dirt") : null;  // charred slope
            case 9: return depth == 0 ? pick(x, y, z, 28, 6, "gravel", 3, "red_sand", 2, "coarse_dirt", 1, "cobblestone") : depth < 2 ? T("gravel") : null;  // dry riverbed
            case 10: return depth == 0 ? pick(x, y, z, 29, 4, "stone", 3, "andesite", 2, "tuff", 1, "cobblestone") : null;  // bare rock top
            case 11: return castleTop(x, y, z, depth, H);  // T-028 castle rock top: rock with patches of moss and grass
            case 12: return depth == 0 ? pick(x, y, z, 34, 4, "gravel", 3, "mud", 2, "clay", 1, "dirt") : depth < 3 ? pick(x, y, z, 35, 2, "dirt", 1, "clay") : null;  // T-028 lake bed
            case 13: { double q = vnoise(x / 9.0, z / 9.0, 41) * 0.7 + vnoise(x / 3.0, z / 3.0, 42) * 0.3;   // T-041 sea bed: patches of gravel, sand, clay and bare stone
                String t = q < 0.42 ? "gravel" : q < 0.62 ? "sand" : q < 0.70 ? "clay" : q < 0.8 ? "gravel" : "stone";
                return depth == 0 ? T(t) : depth < 3 ? T(t.equals("sand") ? "sandstone" : t) : null; }
            case 14: { double q = vnoise(x / 11.0, z / 11.0, 121) * 0.65 + vnoise(x / 4.0, z / 4.0, 122) * 0.35;   // T-054 glacier top: patches of snow on the ice (layers of snow do not hold on it)
                return depth == 0 && q > 0.55 ? T("snow_block") : null; }
            case 15: { double q = vnoise(x / 8.0, z / 8.0, 123) * 0.65 + vnoise(x / 3.0, z / 3.0, 124) * 0.35;     // T-054 earth under the snow: dirt with patches of coarse dirt and gravel
                return depth == 0 ? T(q > 0.68 ? "gravel" : q > 0.55 ? "coarse_dirt" : "dirt") : depth < 4 ? T("dirt") : null; }
            case 16: return null;                                                                            // T-054 bare rock of a steep slope: the rock style itself
            case 17: return depth < 2 ? T("snow_block") : null;                                              // T-054 gentle ground above 120
            default: return null;
        }
    }
    static void column(Tag[] c, int x, int z, int H, int fl, int W, int sf, int rk, int aux) {
        for (int y = fl; y <= MAXY; y++) {
            Tag t;
            if (y > H) t = (W != NONE && y <= W) ? T("water[level=0]") : AIR;
            else if (rk == 6 || rk == 7) t = wall(x, y, z, H, rk == 7, aux);
            else { Tag s = sf > 0 ? surf(sf, x, y, z, H - y, H) : null; t = s != null ? s : rk == 9 ? castleRock(x, y, z, H) : rock(rk, x, y, z); }
            c[y - MINY] = t;
        }
        if (sf == 4 && H + 1 <= MAXY && (W == NONE || W <= H)) c[H + 1 - MINY] = T("snow[layers=" + (1 + (int) (hash(x, 0, z, 9) * 2)) + "]");
        if (rk == 6 || rk == 7) { if (H >= 213 && H <= 215 && H + 1 <= MAXY) c[H + 1 - MINY] = T("snow[layers=1]"); }
    }
    /** the Wall (card «Стена», Р3 party 1): aux = distance to the nearest face (0..), north: rk 7. Socle y..100 masonry, ice body 101..212,
     *  dark bands every 12..16 blocks (face layer only), crest 213..215 packed ice under snow, parapets (H >= 216) of deepslate bricks with a wall on top */
    static Tag wall(int x, int y, int z, int H, boolean north, int dist) {
        if (H >= 216 && y >= 213) return y == H ? T("deepslate_brick_wall[east=low,north=none,south=none,up=true,waterlogged=false,west=low]") : T("deepslate_bricks");
        if (y <= 100) {
            if (dist > 2) return T("cobbled_deepslate");
            if (north && hash(x, y, z, 81) < 0.12) return T("packed_ice");
            return north ? pick(x, y, z, 82, 25, "deepslate_bricks", 15, "polished_deepslate", 30, "cobbled_deepslate", 5, "deepslate_tiles", 25, "cracked_deepslate_bricks")
                         : pick(x, y, z, 83, 35, "deepslate_bricks", 20, "polished_deepslate", 20, "cobbled_deepslate", 15, "deepslate_tiles", 10, "cracked_deepslate_bricks");
        }
        if (y >= 213) return T("packed_ice");
        if (dist <= 2) {
            int yy = y - 100; int period = 14; int ph = (int) (hash(x / 40, 0, 0, 84) * 3);
            if (dist == 0 && Math.floorMod(yy + ph, period) == 0) return hash(x, y, z, 85) < 0.6 ? T("smooth_basalt") : T("tuff");
            if (dist == 0) return pick(x, y, z, 86, 55, "packed_ice", 25, "blue_ice", 10, "ice", 10, "snow_block");
            return pick(x, y, z, 87, 70, "packed_ice", 30, "blue_ice");
        }
        return T("packed_ice");
    }

    static void apply(Path world, Path grid) throws Exception {
        ByteBuffer bb; try (FileChannel fc = FileChannel.open(grid)) { bb = ByteBuffer.allocate((int) fc.size()).order(ByteOrder.LITTLE_ENDIAN); while (bb.hasRemaining() && fc.read(bb) > 0) {} }
        bb.flip(); byte[] mg = new byte[4]; bb.get(mg); if (!new String(mg).equals("LETA")) throw new IOException("not a grid file");
        int x0 = bb.getInt(), z0 = bb.getInt(), w = bb.getInt(), h = bb.getInt(), n = w * h;
        short[] H = new short[n], F = new short[n], W = new short[n]; byte[] S = new byte[n], R = new byte[n], A = new byte[n];
        for (int i = 0; i < n; i++) H[i] = bb.getShort(); for (int i = 0; i < n; i++) F[i] = bb.getShort(); for (int i = 0; i < n; i++) W[i] = bb.getShort();
        bb.get(S); bb.get(R); bb.get(A);
        long t0 = System.currentTimeMillis(); int chunks = 0, missing = 0; long cols = 0, bes = 0, ents = 0;
        try (RegionFileStorage st = open(world, "chunk"); RegionFileStorage es = open(world, "entities")) {
            for (int cz = Math.floorDiv(z0, 16); cz <= Math.floorDiv(z0 + h - 1, 16); cz++) for (int cx = Math.floorDiv(x0, 16); cx <= Math.floorDiv(x0 + w - 1, 16); cx++) {
                boolean any = false; int[] lowest = new int[256]; Arrays.fill(lowest, Integer.MAX_VALUE);
                for (int lz = 0; lz < 16; lz++) for (int lx = 0; lx < 16; lx++) {
                    int x = cx * 16 + lx, z = cz * 16 + lz; if (x < x0 || z < z0 || x >= x0 + w || z >= z0 + h) continue;
                    int i = (z - z0) * w + (x - x0); if (H[i] != NONE) { any = true; lowest[lz * 16 + lx] = Math.max(MINY, F[i]); }
                }
                if (!any) continue;
                ChunkPos cp = new ChunkPos(cx, cz); CompoundTag ch = st.read(cp);
                if (ch == null || !ch.getStringOr("Status", "").endsWith("full")) { missing++; continue; }
                Map<Integer, Integer> yToIdx = new HashMap<>(); Tag[][] b = sections(ch, yToIdx); Tag[] col = new Tag[MAXY - MINY + 1];
                for (int lz = 0; lz < 16; lz++) for (int lx = 0; lx < 16; lx++) {
                    if (lowest[lz * 16 + lx] == Integer.MAX_VALUE) continue;
                    int x = cx * 16 + lx, z = cz * 16 + lz, i = (z - z0) * w + (x - x0), fl = lowest[lz * 16 + lx];
                    column(col, x, z, H[i], fl, W[i], S[i] & 255, R[i] & 255, A[i] & 255);
                    for (int y = fl; y <= MAXY; y++) put(b, lx, y, lz, col[y - MINY]);
                    cols++;
                }
                ListTag secs = ch.getListOrEmpty("sections");
                for (int s = 0; s < 24; s++) {
                    Integer i = yToIdx.get(s - 4); CompoundTag sec;
                    if (i == null) { sec = new CompoundTag(); sec.putByte("Y", (byte) (s - 4)); secs.add(sec); yToIdx.put(s - 4, secs.size() - 1);
                        for (int q = s - 1; q >= 0; q--) { Integer j = yToIdx.get(q - 4); if (j == null) continue;   // a new section takes the biomes of the one below
                            CompoundTag bio = secs.getCompoundOrEmpty(j).getCompoundOrEmpty("biomes"); if (!bio.getListOrEmpty("palette").isEmpty()) { sec.put("biomes", bio.copy()); break; } }
                    } else sec = secs.getCompoundOrEmpty(i);
                    encode(sec, b[s]);
                }
                ListTag keep = new ListTag();
                for (Tag t : ch.getListOrEmpty("block_entities")) { CompoundTag c = (CompoundTag) t; int lx = c.getIntOr("x", 0) & 15, lz = c.getIntOr("z", 0) & 15;
                    if (c.getIntOr("y", 0) >= lowest[lz * 16 + lx]) bes++; else keep.add(c); }
                ch.put("block_entities", keep);
                for (String tk : new String[]{"block_ticks", "fluid_ticks"}) { ListTag kt = new ListTag();
                    for (Tag t : ch.getListOrEmpty(tk)) { CompoundTag c = (CompoundTag) t; int lx = c.getIntOr("x", 0) & 15, lz = c.getIntOr("z", 0) & 15; if (c.getIntOr("y", 0) < lowest[lz * 16 + lx]) kt.add(c); }
                    ch.put(tk, kt); }
                ch.putBoolean("isLightOn", false); ch.remove("Heightmaps"); st.write(cp, ch); chunks++;
                CompoundTag e = es.read(cp);
                if (e != null) { ListTag keepE = new ListTag();
                    for (Tag t : e.getListOrEmpty("Entities")) { CompoundTag c = (CompoundTag) t; ListTag p = c.getListOrEmpty("Pos");
                        int ex = (int) Math.floor(p.getDoubleOr(0, 0)), ey = (int) Math.floor(p.getDoubleOr(1, 0)), ez = (int) Math.floor(p.getDoubleOr(2, 0));
                        if (Math.floorDiv(ex, 16) == cx && Math.floorDiv(ez, 16) == cz && ey >= lowest[(ez & 15) * 16 + (ex & 15)]) ents++; else keepE.add(c); }
                    e.put("Entities", keepE); es.write(cp, e); }
            }
        }
        System.out.printf("apply: %d columns in %d chunks (%d missing/unfinished), removed %d block entities and %d entities, %.1fs%n", cols, chunks, missing, bes, ents, (System.currentTimeMillis() - t0) / 1000.0);
        if (missing > 0) { System.out.println("ERROR: chunks missing (generate them first)"); System.exit(2); }
    }

    // ---------- T-054: the northern winter (server STOPPED) ----------
    // The biome is painted after the generation, so vanilla has not frozen or snowed anything. Mask file: "LETM" + int x0 z0 w h, then
    // uint8 code[w*h]: 0 = leave the column alone; 1 = winter; +2 = no layer of snow is put or changed here (trails with half steps, places of
    // bonfires); +4 = the surface ice is packed_ice; +8 = drifts of 2..3 layers may lie here; +16 = the water is the frame's (wintercheck). In a winter column, from the sky down to the ground:
    //   plants, logs and leaves go, except spruces that stand on the ground (a spruce whose trunk was cut away goes with its crown);
    //   the top of open water becomes ice, flowing water and lava above ground go, powder_snow becomes snow_block;
    //   a layer of snow lies on every surface that can carry it (under the crowns of the spruces too), grass under it is snowy.
    // Besides: water at y >= 60 under a roof with air above it freezes as well; springs above the sea level that could pour out become packed_ice.
    // seal.txt ("x z y1 y2" a line): where still water of the frame has a cave beside it or under it, the open cells y1..y2 of the column become stone.
    // A second run changes nothing.
    static final Set<String> GRASSY = new HashSet<>(Arrays.asList("grass_block", "podzol", "mycelium"));
    static final Map<String, Boolean> CARRY = new HashMap<>();
    /** can a layer of snow lie on the block: a full upper face, not ice, packed_ice, barrier (tag cannot_support_snow_layer) */
    static boolean carries(Tag t) {
        return CARRY.computeIfAbsent(t.toString(), k -> {
            String n = nameOf(t); if (n.equals("ice") || n.equals("packed_ice") || n.equals("barrier") || n.equals("frosted_ice")) return false;
            var st = net.minecraft.world.level.block.state.BlockState.CODEC.parse(NbtOps.INSTANCE, t).getOrThrow();
            return net.minecraft.world.level.block.Block.isFaceFull(st.getCollisionShape(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, net.minecraft.core.BlockPos.ZERO), net.minecraft.core.Direction.UP); });
    }
    static boolean spruce(String n) { return n.equals("spruce_leaves") || n.equals("spruce_log") || n.equals("spruce_wood"); }
    static boolean airy(String n) { return n.equals("air") || n.equals("cave_air") || n.equals("void_air"); }
    static long key(int x, int y, int z) { return ((long) (x + 4096) << 26) | ((long) (z + 4096) << 10) | (y - MINY); }
    /** a cell that water would run into */
    static boolean open(Tag t) { String n = nameOf(t); return airy(n) || (n.equals("water") || n.equals("lava")) && flowing(t) || kind(n) == 1 && !n.equals("water") && !n.equals("lava") && !n.equals("barrier") && !n.contains("kelp") && !n.contains("seagrass"); }
    static void snow(Path world, Path mask, Path seal) throws Exception {
        HashMap<Long, int[]> sealed = new HashMap<>(); int nseal = 0;
        if (seal != null) for (String l : Files.readAllLines(seal)) { String[] f = l.split(" "); sealed.put(key(Integer.parseInt(f[0]), 0, Integer.parseInt(f[1])), new int[]{Integer.parseInt(f[2]), Integer.parseInt(f[3])}); }
        ByteBuffer bb = ByteBuffer.wrap(Files.readAllBytes(mask)).order(ByteOrder.LITTLE_ENDIAN); byte[] mg = new byte[4]; bb.get(mg); if (!new String(mg).equals("LETM")) throw new IOException("not a mask file");
        int x0 = bb.getInt(), z0 = bb.getInt(), w = bb.getInt(), h = bb.getInt(); byte[] M = new byte[w * h]; bb.get(M);
        long t0 = System.currentTimeMillis(); HashMap<Long, Boolean> logs = new HashMap<>(), leaves = new HashMap<>(); ArrayDeque<Long> q = new ArrayDeque<>(); int cx1 = Math.floorDiv(x0, 16), cz1 = Math.floorDiv(z0, 16), cx2 = Math.floorDiv(x0 + w - 1, 16), cz2 = Math.floorDiv(z0 + h - 1, 16);
        long[] n = new long[12]; int chunks = 0;                     // 0 snow, 1 ice, 2 plants, 3 trees, 4 springs, 5 powder, 6 columns changed, 7 grass, 8 lava
        boolean[] any = new boolean[(cx2 - cx1 + 1) * (cz2 - cz1 + 1)];
        for (int i = 0; i < M.length; i++) if (M[i] != 0) any[(Math.floorDiv(z0 + i / w, 16) - cz1) * (cx2 - cx1 + 1) + Math.floorDiv(x0 + i % w, 16) - cx1] = true;
        try (RegionFileStorage st = open(world, "chunk")) {
            // 1. every spruce of the area and of the chunks round it: what stands on the ground stays
            for (int cz = cz1 - 1; cz <= cz2 + 1; cz++) for (int cx = cx1 - 1; cx <= cx2 + 1; cx++) {
                boolean near = false; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) if (cz + a >= cz1 && cz + a <= cz2 && cx + b >= cx1 && cx + b <= cx2 && any[(cz + a - cz1) * (cx2 - cx1 + 1) + cx + b - cx1]) near = true;
                if (!near) continue;
                CompoundTag ch = st.read(new ChunkPos(cx, cz)); if (ch == null) continue;
                ListTag secs = ch.getListOrEmpty("sections"); boolean has = false;
                for (int i = 0; i < secs.size() && !has; i++) for (Tag p : secs.getCompoundOrEmpty(i).getCompoundOrEmpty("block_states").getListOrEmpty("palette")) if (spruce(nameOf(p))) { has = true; break; }
                if (!has) continue;
                Tag[][] b = sections(ch, new HashMap<>());
                for (int s = 0; s < 24; s++) for (int i = 0; i < 4096; i++) { String nm = nameOf(b[s][i]); if (!spruce(nm)) continue;
                    int y = MINY + s * 16 + (i >> 8), lz = (i >> 4) & 15, lx = i & 15; long k = key(cx * 16 + lx, y, cz * 16 + lz);
                    if (nm.equals("spruce_leaves")) { leaves.put(k, false); continue; }
                    boolean base = false; if (y > MINY) { String u = nameOf(at(b, lx, y - 1, lz)); base = kind(u) == 0 && !u.equals("snow"); }
                    logs.put(k, base); if (base) q.add(k); }
            }
            while (!q.isEmpty()) { long k = q.poll(); int y = (int) (k & 1023), z = (int) ((k >> 10) & 0xffff), x = (int) (k >> 26);
                for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) { long k2 = ((long) (x + a) << 26) | ((long) (z + b) << 10) | (y + c); if (Boolean.FALSE.equals(logs.get(k2))) { logs.put(k2, true); q.add(k2); } } }
            ArrayDeque<long[]> ql = new ArrayDeque<>(); for (var e : logs.entrySet()) if (e.getValue()) ql.add(new long[]{e.getKey(), 0});
            long[] D6 = {1, -1, 1L << 10, -(1L << 10), 1L << 26, -(1L << 26)};
            while (!ql.isEmpty()) { long[] e = ql.poll(); if (e[1] >= 6) continue; for (long d : D6) { long k2 = e[0] + d; if (Boolean.FALSE.equals(leaves.get(k2))) { leaves.put(k2, true); ql.add(new long[]{k2, e[1] + 1}); } } }
            // 2. the winter
            for (int cz = cz1; cz <= cz2; cz++) for (int cx = cx1; cx <= cx2; cx++) {
                if (!any[(cz - cz1) * (cx2 - cx1 + 1) + cx - cx1]) continue;
                ChunkPos cp = new ChunkPos(cx, cz); CompoundTag ch = st.read(cp); if (ch == null || !ch.getStringOr("Status", "").endsWith("full")) { System.out.println("ERROR: chunk missing " + cx + " " + cz); System.exit(2); }
                Map<Integer, Integer> yToIdx = new HashMap<>(); Tag[][] b = sections(ch, yToIdx); boolean[] dirty = new boolean[24]; boolean chunkChanged = false;
                for (int lz = 0; lz < 16; lz++) for (int lx = 0; lx < 16; lx++) {
                    int x = cx * 16 + lx, z = cz * 16 + lz; if (x < x0 || z < z0 || x >= x0 + w || z >= z0 + h) continue; int code = M[(z - z0) * w + (x - x0)]; if (code == 0) continue;
                    Tag[] col = new Tag[MAXY - MINY + 1]; for (int y = MINY; y <= MAXY; y++) col[y - MINY] = at(b, lx, y, lz);
                    int g = NONE; boolean lay = (code & 2) == 0; Tag above = AIR;
                    for (int y = MAXY; y > MINY; y--) { int i = y - MINY; Tag t = col[i]; String nm = nameOf(t); if (airy(nm) || nm.equals("barrier")) { if (nm.equals("barrier") && wetBarrier(t)) break; continue; }
                        if (nm.equals("snow")) { if (lay) col[i] = AIR; continue; }
                        if (nm.equals("water") || nm.equals("bubble_column") || nm.contains("kelp") || nm.contains("seagrass")) {
                            if (flowing(t)) { col[i] = AIR; n[4]++; continue; }
                            col[i] = T((code & 4) != 0 ? "packed_ice" : "ice"); n[1]++; if (nameOf(col[i - 1]).equals("tall_seagrass")) col[i - 1] = T("water[level=0]"); break; }
                        if (nm.equals("ice") || nm.equals("packed_ice") && (code & 4) != 0) { col[i] = T((code & 4) != 0 ? "packed_ice" : "ice"); break; }
                        if (nm.equals("lava")) { if (flowing(t)) { col[i] = AIR; continue; } col[i] = T("stone"); n[8]++; g = y; break; }
                        if (nm.equals("powder_snow")) { col[i] = T("snow_block"); n[5]++; g = y; break; }
                        int k = kind(nm);
                        if (k == 2 || k == 3) { Boolean keep = nm.equals("spruce_leaves") ? leaves.get(key(x, y, z)) : logs.get(key(x, y, z)); if (Boolean.TRUE.equals(keep)) { if (lay && carries(t) && y < MAXY && airy(nameOf(col[i + 1]))) col[i + 1] = T("snow[layers=1]"); continue; } col[i] = AIR; n[3]++; continue; }
                        if (k == 1 && !nm.equals("glow_lichen")) { col[i] = AIR; n[2]++; continue; }
                        if (nm.equals("glow_lichen")) { col[i] = AIR; n[2]++; continue; }
                        if (nm.endsWith("banner") || nm.endsWith("_fence")) break;
                        g = y; break; }
                    if (g != NONE) { int i = g - MINY; Tag t = col[i]; String nm = nameOf(t);
                        while (nm.equals("powder_snow")) { col[i] = T("snow_block"); nm = "snow_block"; }
                        for (int j = i - 1; j > 0; j--) if (nameOf(col[j]).equals("powder_snow")) { col[j] = T("snow_block"); n[5]++; }
                        if (lay && g < MAXY && airy(nameOf(col[i + 1])) && carries(col[i])) { double q3 = vnoise(x / 13.0, z / 13.0, 131) * 0.7 + vnoise(x / 5.0, z / 5.0, 132) * 0.3; int layers = (code & 8) == 0 ? 1 : q3 > 0.68 ? 3 : q3 > 0.57 ? 2 : 1; col[i + 1] = T("snow[layers=" + layers + "]"); }
                        if (GRASSY.contains(nm) && !nameOf(col[i + 1]).equals("barrier")) col[i] = T(nm + "[snowy=" + (nameOf(col[i + 1]).equals("snow") || nameOf(col[i + 1]).equals("snow_block")) + "]");
                    }
                    for (int y = 40; y <= MAXY; y++) { int i = y - MINY; String nm = nameOf(col[i]); if (spruce(nm) && !Boolean.TRUE.equals(nm.equals("spruce_leaves") ? leaves.get(key(x, y, z)) : logs.get(key(x, y, z)))) { col[i] = AIR; n[3]++; } if (nm.equals("snow") && !carries(col[i - 1]) && !nameOf(col[i - 1]).equals("snow")) col[i] = AIR; }      // crowns cut off under an overhang, and the snow that lay on them; a natural crown can stand where a marker is put (its column keeps its snow): the snow of the crown on top of the banner goes too
                    for (int y = MAXY - 1; y >= 60; y--) { int i = y - MINY; String nm = nameOf(col[i]); if (!nm.equals("water")) continue; boolean fl = flowing(col[i]); String up = nameOf(col[i + 1]);
                        if (fl) { if (y >= 63 || airy(up)) { col[i] = AIR; n[4]++; } continue; }
                        if (airy(up)) { col[i] = T((code & 4) != 0 ? "packed_ice" : "ice"); n[1]++; continue; }
                        if (y >= 63 && !up.equals("water") && !up.equals("ice") && !up.equals("packed_ice")) { boolean open = lx == 0 || lx == 15 || lz == 0 || lz == 15; String dn = nameOf(col[i - 1]); int kd = kind(dn); if (airy(dn) || flowing(col[i - 1]) || kd > 0 && kd < 4) open = true;
                            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) { int a = lx + d[0], c = lz + d[1]; if (a < 0 || c < 0 || a > 15 || c > 15) continue; Tag t = at(b, a, y, c); int kk = kind(nameOf(t)); if (airy(nameOf(t)) || flowing(t) || kk > 0 && kk < 4) open = true; }     // a plant or a tree next to it goes in this pass
                            if (open) { col[i] = T("packed_ice"); n[4]++; } } }
                    for (int y = 56; y <= MAXY; y++) if (nameOf(col[y - MINY]).equals("lava")) { col[y - MINY] = T("stone"); n[8]++; }     // a pocket of lava in a hillside runs out over the snow
                    for (int y = 56; y <= MAXY; y++) { String nm = nameOf(col[y - MINY]), dn = nameOf(col[y - MINY - 1]); if ((nm.equals("sand") || nm.equals("gravel")) && (dn.equals("water") || airy(dn))) { col[y - MINY] = T("dirt"); n[9]++; } }     // it would fall at the first step and leave a hole in the ice
                    int[] sr = sealed.get(key(x, 0, z)); if (sr != null) for (int y = sr[0]; y <= sr[1]; y++) if (open(col[y - MINY])) { col[y - MINY] = T("stone"); nseal++; }
                    boolean ch1 = false;
                    for (int y = MINY; y <= MAXY; y++) { Tag o = at(b, lx, y, lz); Tag t = col[y - MINY]; if (o != t && !o.toString().equals(t.toString())) { put(b, lx, y, lz, t); dirty[(y - MINY) >> 4] = true; ch1 = true; String a = nameOf(t); if (a.equals("snow")) n[0]++; } }
                    if (ch1) { n[6]++; chunkChanged = true; }
                }
                // the bees of a nest that is gone and the like: no block entity without its block
                ListTag be0 = ch.getListOrEmpty("block_entities"), be1 = new ListTag(); for (Tag t : be0) { CompoundTag c = (CompoundTag) t; int y = c.getIntOr("y", 0); if (y < MINY || y > MAXY || !airy(nameOf(at(b, c.getIntOr("x", 0) & 15, y, c.getIntOr("z", 0) & 15)))) be1.add(t); }
                if (be1.size() != be0.size()) { ch.put("block_entities", be1); chunkChanged = true; }
                if (!chunkChanged) continue;
                ListTag secs = ch.getListOrEmpty("sections");
                for (int s = 0; s < 24; s++) { if (!dirty[s]) continue; Integer i = yToIdx.get(s - 4); CompoundTag sec;
                    if (i == null) { sec = new CompoundTag(); sec.putByte("Y", (byte) (s - 4)); secs.add(sec); yToIdx.put(s - 4, secs.size() - 1);
                        for (int p = s - 1; p >= 0; p--) { Integer j = yToIdx.get(p - 4); if (j == null) continue; CompoundTag bio = secs.getCompoundOrEmpty(j).getCompoundOrEmpty("biomes"); if (!bio.getListOrEmpty("palette").isEmpty()) { sec.put("biomes", bio.copy()); break; } }
                    } else sec = secs.getCompoundOrEmpty(i);
                    encode(sec, b[s]); }
                for (String tk : new String[]{"block_ticks", "fluid_ticks"}) { ListTag kt = new ListTag(); for (Tag t : ch.getListOrEmpty(tk)) if (((CompoundTag) t).getIntOr("y", 0) < 40) kt.add(t); ch.put(tk, kt); }
                ch.putBoolean("isLightOn", false); ch.remove("Heightmaps"); st.write(cp, ch); chunks++;
            }
        }
        System.out.printf("snow: %d columns changed in %d chunks: layers %d, ice %d, plants %d, blocks of trees %d, springs and flows %d, powder snow %d, lava %d, hanging sand %d, caves shut off from the water %d, %.1fs%n", n[6], chunks, n[0], n[1], n[2], n[3], n[4], n[5], n[8], n[9], nseal, (System.currentTimeMillis() - t0) / 1000.0);
    }

    static void look(Path world, Path rays) throws Exception {
        Map<Long, Tag[][]> cache = new HashMap<>(); int n = 0;
        try (RegionFileStorage st = open(world, "chunk")) {
            for (String l : Files.readAllLines(rays)) { String[] f = l.split(" "); double[] p = new double[6]; for (int i = 0; i < 6; i++) p[i] = Double.parseDouble(f[i]);
                double L = Math.sqrt((p[3] - p[0]) * (p[3] - p[0]) + (p[4] - p[1]) * (p[4] - p[1]) + (p[5] - p[2]) * (p[5] - p[2])); String hit = "-";
                for (double t = 0.3; t < L - 0.1 && hit.equals("-"); t += 0.05) { int x = (int) Math.floor(p[0] + (p[3] - p[0]) * t / L), y = (int) Math.floor(p[1] + (p[4] - p[1]) * t / L), z = (int) Math.floor(p[2] + (p[5] - p[2]) * t / L);
                    long c = ((long) (x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL); Tag[][] b = cache.get(c); if (b == null) { b = sections(st.read(new ChunkPos(x >> 4, z >> 4)), new HashMap<>()); cache.put(c, b); }
                    String nm = nameOf(at(b, x & 15, y, z & 15)); if (!airy(nm) && !nm.equals("snow") && !nm.equals("barrier") && !nm.endsWith("banner") && !nm.endsWith("_fence")) hit = nm + "@" + x + "," + y + "," + z; }
                System.out.println("L " + n++ + " " + hit); } }
    }

    // T-054: tools/build/r3_check.py snow, trees, ore. Looks at the finished blocks only (none of the decisions of snow()): one line per finding,
    // "<name> <count> <up to 8 places x,y,z=block>". Columns of the mask with code 0 or +2 are left out of `bare` only.
    static boolean inside(long k, int x0, int z0, int w, int h) { int x = (int) (k >> 26) - 4096, z = (int) ((k >> 10) & 0xffff) - 4096; return x >= x0 && z >= z0 && x < x0 + w && z < z0 + h; }
    static final Set<String> SEEN_ICE = new HashSet<>(Arrays.asList("ice", "packed_ice", "blue_ice", "frosted_ice"));
    static void winterCheck(Path world, Path mask) throws Exception {
        ByteBuffer bb = ByteBuffer.wrap(Files.readAllBytes(mask)).order(ByteOrder.LITTLE_ENDIAN); bb.position(4); int x0 = bb.getInt(), z0 = bb.getInt(), w = bb.getInt(), h = bb.getInt(); byte[] M = new byte[w * h]; bb.get(M);
        TreeMap<String, Integer> n = new TreeMap<>(); Map<String, StringBuilder> eg = new HashMap<>();
        for (String s : new String[]{"open_water", "flowing_above_62", "flowing_under_sky", "lava_under_sky", "lava_above_55", "powder_snow", "bare", "snow_on_nothing", "plants", "alien_trees", "floating_logs", "floating_leaves", "ore", "structure_starts", "block_entities", "water_open", "grass_not_snowy", "columns", "covered", "ice_top"}) n.put(s, 0);
        class R { void hit(String k, int x, int y, int z, String b) { if (n.merge(k, 1, Integer::sum) <= Integer.getInteger("le.eg", 8)) eg.computeIfAbsent(k, q -> new StringBuilder()).append(' ').append(x).append(',').append(y).append(',').append(z).append('=').append(b); } } R r = new R();
        HashSet<Long> wet = new HashSet<>(), hollow = new HashSet<>(), logs = new HashSet<>(), good = new HashSet<>(), leaves = new HashSet<>(); ArrayDeque<long[]> q = new ArrayDeque<>();
        int cx1 = Math.floorDiv(x0, 16), cz1 = Math.floorDiv(z0, 16), cx2 = Math.floorDiv(x0 + w - 1, 16), cz2 = Math.floorDiv(z0 + h - 1, 16);
        try (RegionFileStorage st = open(world, "chunk")) {
            // the chunks of the area and one row round them, as in snow(): what stands out there may hold a crown in here, it is not looked at itself
            for (int cz = cz1 - 1; cz <= cz2 + 1; cz++) for (int cx = cx1 - 1; cx <= cx2 + 1; cx++) { boolean in = cz >= cz1 && cz <= cz2 && cx >= cx1 && cx <= cx2;
                CompoundTag ch = st.read(new ChunkPos(cx, cz)); if (ch == null) { if (in) r.hit("missing", cx * 16, 0, cz * 16, "chunk"); continue; } Tag[][] b = sections(ch, new HashMap<>());
                if (in) { CompoundTag starts = ch.getCompoundOrEmpty("structures").getCompoundOrEmpty("starts"); for (String k : starts.keySet()) r.hit("structure_starts", cx * 16, 0, cz * 16, k);
                for (Tag t : ch.getListOrEmpty("block_entities")) { CompoundTag c = (CompoundTag) t; r.hit("block_entities", c.getIntOr("x", 0), c.getIntOr("y", 0), c.getIntOr("z", 0), c.getStringOr("id", "?").replace("minecraft:", "")); } }
                for (int s = 0; s < 24; s++) { boolean look = false; Tag last = null; String nm = "";
                    for (int i = 0; i < 4096; i++) { Tag t = b[s][i]; if (t != last) { last = t; nm = nameOf(t); look = nm.endsWith("_ore") || nm.equals("ancient_debris") || nm.startsWith("raw_") || nm.equals("powder_snow") || nm.endsWith("spruce_log") || nm.equals("spruce_leaves") || nm.equals("spawner"); }
                        if (!look) continue; int y = MINY + s * 16 + (i >> 8), z = cz * 16 + ((i >> 4) & 15), x = cx * 16 + (i & 15); boolean mine = in && z < z0 + h;
                        if (nm.equals("powder_snow")) { if (mine) r.hit("powder_snow", x, y, z, nm); }
                        else if (nm.equals("spruce_leaves")) leaves.add(key(x, y, z));
                        else if (nm.endsWith("spruce_log")) { long k = key(x, y, z); logs.add(k); String u = y > MINY ? nameOf(at(b, x & 15, y - 1, z & 15)) : "stone"; if (kind(u) == 0 && !airy(u)) { good.add(k); q.add(new long[]{k}); } }
                        else if (mine) r.hit("ore", x, y, z, nm); } }
                if (!in) continue;
                for (int lz = 0; lz < 16; lz++) for (int lx = 0; lx < 16; lx++) {
                    int x = cx * 16 + lx, z = cz * 16 + lz; if (x < x0 || z < z0 || x >= x0 + w || z >= z0 + h) continue; int code = M[(z - z0) * w + (x - x0)]; n.merge("columns", 1, Integer::sum);
                    boolean lake = false; for (int[] d : new int[][]{{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}}) { int i = x - x0 + d[0], j = z - z0 + d[1]; if (i >= 0 && j >= 0 && i < w && j < h && (M[j * w + i] & 16) != 0) lake = true; }
                    if (lake) for (int yy = 0; yy <= 62; yy++) { Tag v = at(b, lx, yy, lz); if (open(v)) hollow.add(key(x, yy, z)); }
                    if ((code & 16) != 0) for (int yy = 62; yy > 0; yy--) { String v = nameOf(at(b, lx, yy, lz)); if (kind(v) == 0 && !SEEN_ICE.contains(v)) break; wet.add(key(x, yy, z)); }      // from the ice down to the bed; a lake of the seed deeper under it is not ours
                    int y = MAXY; String nm = "air"; Tag t = AIR; for (; y > MINY; y--) { t = at(b, lx, y, lz); nm = nameOf(t); if (!airy(nm) && !nm.equals("barrier")) break; if (wetBarrier(t)) break; }
                    if (wetBarrier(t)) continue;
                    if (nm.equals("water")) r.hit(flowing(t) ? "flowing_under_sky" : "open_water", x, y, z, nm); else if (nm.equals("lava")) r.hit("lava_under_sky", x, y, z, nm);
                    else if (nm.equals("snow")) { n.merge("covered", 1, Integer::sum); Tag u = at(b, lx, y - 1, lz); if (!carries(u) && !nameOf(u).equals("snow")) r.hit("snow_on_nothing", x, y, z, nameOf(u)); if (GRASSY.contains(nameOf(u)) && !u.toString().contains("snowy:\"true\"")) r.hit("grass_not_snowy", x, y, z, nameOf(u)); }
                    else if (SEEN_ICE.contains(nm)) n.merge("ice_top", 1, Integer::sum);
                    else if ((code & 1) != 0 && (code & 2) == 0 && carries(t)) r.hit(nameOf(at(b, lx, Math.min(MAXY, y + 1), lz)).equals("barrier") ? "under_barrier" : "bare", x, y, z, nm);
                    if (code != 0) for (int yy = y; yy > y - 40 && yy > MINY; yy--) { String v = nameOf(at(b, lx, yy, lz)); int k = kind(v); if (k == 0 && !v.equals("snow_block")) break; if ((k == 2 || k == 3) && !v.startsWith("spruce")) r.hit("alien_trees", x, yy, z, v); if (k == 1 && !airy(v) && !v.equals("snow") && !v.equals("barrier")) r.hit("plants", x, yy, z, v); if (k == 4) break; }
                    for (int yy = 63; yy < 200; yy++) { Tag v = at(b, lx, yy, lz); if (nameOf(v).equals("water") && flowing(v)) r.hit("flowing_above_62", x, yy, z, "water"); }
                    if (code != 0) for (int yy = 56; yy < 200; yy++) if (nameOf(at(b, lx, yy, lz)).equals("lava")) r.hit("lava_above_55", x, yy, z, "lava");
                }
            }
        }
        while (!q.isEmpty()) { long k = q.poll()[0]; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) { long k2 = k + ((long) a << 26) + ((long) b << 10) + c; if (logs.contains(k2) && good.add(k2)) q.add(new long[]{k2}); } }
        for (long k : wet) for (long d : new long[]{-1, 1L << 10, -(1L << 10), 1L << 26, -(1L << 26)}) if (hollow.contains(k + d)) { r.hit("water_open", (int) (k >> 26) - 4096, (int) (k & 1023) + MINY, (int) ((k >> 10) & 0xffff) - 4096, "water"); break; }
        for (long k : logs) if (!good.contains(k) && inside(k, x0, z0, w, h)) r.hit("floating_logs", (int) (k >> 26) - 4096, (int) (k & 1023) + MINY, (int) ((k >> 10) & 0xffff) - 4096, "log");
        HashSet<Long> held = new HashSet<>(); for (long k : good) q.add(new long[]{k, 0}); long[] D6 = {1, -1, 1L << 10, -(1L << 10), 1L << 26, -(1L << 26)};
        while (!q.isEmpty()) { long[] e = q.poll(); if (e[1] >= 6) continue; for (long d : D6) { long k2 = e[0] + d; if (leaves.contains(k2) && held.add(k2)) q.add(new long[]{k2, e[1] + 1}); } }
        for (long k : leaves) if (!held.contains(k) && inside(k, x0, z0, w, h)) r.hit("floating_leaves", (int) (k >> 26) - 4096, (int) (k & 1023) + MINY, (int) ((k >> 10) & 0xffff) - 4096, "leaves");
        n.put("spruce_logs", (int) logs.stream().filter(k -> inside(k, x0, z0, w, h)).count()); n.put("spruce_leaves", (int) leaves.stream().filter(k -> inside(k, x0, z0, w, h)).count());
        for (var e : n.entrySet()) System.out.println("W " + e.getKey() + " " + e.getValue() + (eg.containsKey(e.getKey()) ? eg.get(e.getKey()) : ""));
    }
}
