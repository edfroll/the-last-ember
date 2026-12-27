import java.io.File;
import java.lang.instrument.Instrumentation;
import java.nio.file.*;
import java.util.List;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.world.entity.player.ChatVisiblity;

/**
 * Dev-only Java agent for the LOCAL test client (never shipped with the map). Watches <gameDir>/shot-request.txt;
 * each line "<name> <hud:0|1>" -> saves screenshots/<name>.png from the real render target, then writes shot-done.txt.
 * Needs no OS permissions (no key injection, no screen recording). Launch via tools/client_launch.py.
 */
public class ShotAgent {
    static volatile boolean ATTACK = false;
    static volatile long RAPID_END = 0; static volatile int RAPID_MS = 100;   // !use_rapid <ms> [every_ms]: right clicks in a row (T-025 review: the door)
    static volatile long DRAGON_END = 0;   // !dragonlog <ms> (T-051)
    static void grabbed(Minecraft mc, boolean on) {
        try { var f = net.minecraft.client.MouseHandler.class.getDeclaredField("mouseGrabbed"); f.setAccessible(true); f.setBoolean(mc.mouseHandler, on); } catch (Throwable e) { e.printStackTrace(); }
    }
    public static void premain(String args, Instrumentation inst) {
        Thread t = new Thread(() -> {
            Path dir = Paths.get(args), req = dir.resolve("shot-request.txt"), done = dir.resolve("shot-done.txt");
            try { Thread.sleep(25000); } catch (InterruptedException e) { return; }  // do not touch Minecraft during startup
            while (true) {
                try {
                    Thread.sleep(50);    // T-040: was 200 (with the 500 below every answer took ~0.85 s: the walk bot ran on past its jumps)
                    if (!Files.exists(req)) {
                        // camera must never sit on the death screen: auto-respawn (saved player data may be dead)
                        Minecraft m = Minecraft.getInstance();
                        if (m != null && m.gui.screen() != null && m.gui.screen().getClass().getName().endsWith("PackConfirmScreen")) m.execute(() -> {  // accept the server resource pack
                            try { var sc = m.gui.screen(); var f = net.minecraft.client.gui.screens.ConfirmScreen.class.getDeclaredField("callback"); f.setAccessible(true);
                                  ((it.unimi.dsi.fastutil.booleans.BooleanConsumer) f.get(sc)).accept(true); } catch (Exception ex) { ex.printStackTrace(); }
                        });
                        if (m != null && m.player != null && m.player.isDeadOrDying()) m.execute(() -> { if (m.player != null && m.player.isDeadOrDying()) m.player.respawn(); });
                        continue;
                    }
                    List<String> lines = Files.readAllLines(req);
                    Files.delete(req);
                    Minecraft mc = Minecraft.getInstance();
                    if (mc == null || mc.player == null) { Files.writeString(done, "no-player\n"); continue; }
                    StringBuilder res = new StringBuilder();
                    boolean slow = false;   // T-040: only movement keys (the walk bot) and !fps are answered at once; clicks and frames keep the old 0.5 s
                    boolean quick = !lines.isEmpty() && lines.get(0).trim().equals("!quick");   // T-053: a fight: the lines of this request go one a client tick, the answer comes at once (a blow took 0.7 s, a man strikes every 0.6)
                    for (String line : lines) {
                        if (line.trim().equals("!quick")) continue;
                        String[] p = line.trim().split("\\s+");
                        if (p[0].isEmpty()) continue;
                        if (p[0].equals("!fps")) { res.append("fps ").append(mc.getFps()).append('\n'); continue; }  // perf report (T-008)
                        if (p[0].startsWith("!")) { // input actions for tests: !use (right click), !drop (Q), !sneak_on / !sneak_off
                            String act = p[0].substring(1);
                            if (!java.util.Set.of("fwd_on", "fwd_off", "sneak_on", "sneak_off", "jump_on", "jump_off", "hop").contains(act)) slow = true;
                            mc.execute(() -> {
                                if (mc.gui.screen() != null && !act.startsWith("trade") && !act.startsWith("menu")) { if (mc.player != null && mc.gui.screen() instanceof net.minecraft.client.gui.screens.inventory.AbstractContainerScreen) mc.player.closeContainer(); else mc.gui.setScreen(null); }   // a container is closed properly (the server gets the packet: the items of a trade window come back)
                                switch (act) {
                                    case "use" -> KeyMapping.click(mc.options.keyUse.getDefaultKey());
                                    case "drop" -> KeyMapping.click(mc.options.keyDrop.getDefaultKey());
                                    case "swap" -> KeyMapping.click(mc.options.keySwapOffhand.getDefaultKey());   // F (T-014)
                                    case "trade_sel" -> { if (mc.player != null && mc.player.containerMenu instanceof net.minecraft.world.inventory.MerchantMenu && mc.getConnection() != null) mc.getConnection().send(new net.minecraft.network.protocol.game.ServerboundSelectTradePacket(Integer.parseInt(p.length > 1 ? p[1] : "0"))); }   // T-017: select trade N in the open merchant screen
                                    case "trade_take" -> { if (mc.player != null && mc.player.containerMenu instanceof net.minecraft.world.inventory.MerchantMenu mm) mc.gameMode.handleContainerInput(mm.containerId, 2, 0, net.minecraft.world.inventory.ContainerInput.QUICK_MOVE, mc.player); }   // shift-click the result
                                    case "sneak_on" -> KeyMapping.set(mc.options.keyShift.getDefaultKey(), true);
                                    case "sneak_off" -> KeyMapping.set(mc.options.keyShift.getDefaultKey(), false);
                                    case "fwd_on" -> KeyMapping.set(mc.options.keyUp.getDefaultKey(), true);     // walk bot (T-008)
                                    case "fwd_off" -> KeyMapping.set(mc.options.keyUp.getDefaultKey(), false);
                                    case "back_on" -> KeyMapping.set(mc.options.keyDown.getDefaultKey(), true);  // a step back after a blow (T-053)
                                    case "back_off" -> KeyMapping.set(mc.options.keyDown.getDefaultKey(), false);
                                    case "use_on" -> KeyMapping.set(mc.options.keyUse.getDefaultKey(), true);    // hold right mouse (shield, bow)
                                    case "use_off" -> KeyMapping.set(mc.options.keyUse.getDefaultKey(), false);
                                    case "jump_on" -> KeyMapping.set(mc.options.keyJump.getDefaultKey(), true);  // jump uses the held state
                                    case "jump_off" -> KeyMapping.set(mc.options.keyJump.getDefaultKey(), false);
                                    case "hop" -> { KeyMapping.set(mc.options.keyShift.getDefaultKey(), false); KeyMapping.set(mc.options.keyJump.getDefaultKey(), true); }   // T-026: stand up and jump in the same tick (from a sneak at an edge)
                                    case "attack_on" -> { KeyMapping.set(mc.options.keyAttack.getDefaultKey(), true); ATTACK = true; }   // hold left mouse: break a block (T-025); vanilla mines on a held key only with the mouse grabbed (a focused window): the agent marks it so (below)
                                    case "use_rapid" -> { RAPID_MS = Math.max(20, Integer.parseInt(p.length > 2 ? p[2] : "100")); RAPID_END = System.currentTimeMillis() + Integer.parseInt(p.length > 1 ? p[1] : "3000"); }
                                    case "menu_qmove" -> { if (mc.player != null && mc.player.containerMenu != null && mc.player.containerMenu.containerId != 0) mc.gameMode.handleContainerInput(mc.player.containerMenu.containerId, Integer.parseInt(p.length > 1 ? p[1] : "0"), 0, net.minecraft.world.inventory.ContainerInput.QUICK_MOVE, mc.player); }   // T-025: shift-click slot N of the open menu (anvil)
                                    case "attack_off" -> { KeyMapping.set(mc.options.keyAttack.getDefaultKey(), false); if (ATTACK) grabbed(mc, false); ATTACK = false; if (mc.gameMode != null) mc.gameMode.stopDestroyBlock(); }
                                    case "hit" -> KeyMapping.click(mc.options.keyAttack.getDefaultKey());   // one left click at what the crosshair is on: an entity takes a real blow (T-051)
                                    case "hitboxes_on", "hitboxes_off" -> mc.debugEntries.setStatus(net.minecraft.client.gui.components.debug.DebugScreenEntries.ENTITY_HITBOXES,   // T-051
                                        act.equals("hitboxes_on") ? net.minecraft.client.gui.components.debug.DebugScreenEntryStatus.ALWAYS_ON : net.minecraft.client.gui.components.debug.DebugScreenEntryStatus.NEVER);
                                    case "dragonlog" -> DRAGON_END = System.currentTimeMillis() + Integer.parseInt(p.length > 1 ? p[1] : "5000");   // dragon-log.txt: the dragon as this client has it (T-051)
                                    default -> {}
                                }
                            });
                            Thread.sleep(quick ? 50 : 150);
                            res.append(p[0]).append(" ok\n");
                            continue;
                        }
                        slow = true;
                        boolean hud = p.length > 1 && p[1].equals("1");
                        java.util.Set<String> fl = new java.util.HashSet<>(java.util.Arrays.asList(p).subList(Math.min(2, p.length), p.length));
                        boolean keep = fl.contains("keep");     // "<name> 1 keep": the open screen (a book, the inventory) stays in the frame
                        boolean clean = fl.contains("clean");   // "<name> 1 clean": the chat is cleared before the frame (a "Saved screenshot" line of the frame before may still come later: wait 10 s)
                        Object lock = new Object();
                        boolean[] ok = {false};
                        Path shots = Paths.get(mc.gameDirectory.getPath(), "screenshots");
                        Files.createDirectories(shots);
                        mc.execute(() -> {
                            if (mc.gui.screen() != null && !keep) mc.gui.setScreen(null);  // close pause menu etc.
                            if (!hud || clean) { mc.options.chatVisibility().set(ChatVisiblity.HIDDEN); mc.gui.hud.getChat().clearMessages(false); }  // no chat / "Saved screenshot"
                            boolean wasHidden = mc.gui.hud.isHidden();
                            if (wasHidden == hud) mc.gui.hud.toggle();
                            // capture on a later frame so the HUD state has been rendered
                            mc.execute(() -> mc.execute(() -> {
                                Screenshot.grab(mc, false);  // same path as F2: screenshots/<timestamp>.png, written async
                                if (wasHidden == hud) mc.gui.hud.toggle();
                                synchronized (lock) { ok[0] = true; lock.notifyAll(); }
                            }));
                        });
                        synchronized (lock) { if (!ok[0]) lock.wait(15000); }
                        Path target = shots.resolve(p[0] + ".png");
                        Files.deleteIfExists(target);
                        long end = System.currentTimeMillis() + 8000; Path found = null;
                        while (found == null && System.currentTimeMillis() < end) {
                            Thread.sleep(150);
                            try (var st = Files.list(shots)) {
                                found = st.filter(f -> f.getFileName().toString().matches("\\d{4}-.*\\.png")).max((x, y) -> Long.compare(x.toFile().lastModified(), y.toFile().lastModified())).orElse(null);
                            }
                        }
                        mc.execute(() -> mc.options.chatVisibility().set(ChatVisiblity.FULL));
                        if (found != null) Files.move(found, target, StandardCopyOption.REPLACE_EXISTING); else ok[0] = false;
                        res.append(p[0]).append(ok[0] ? " ok\n" : " timeout\n");
                    }
                    if (slow && !quick) Thread.sleep(500);
                    Files.writeString(done, res.toString());
                } catch (Throwable e) { try { Files.writeString(dir.resolve("shot-done.txt"), "error " + e + "\n"); } catch (Exception ignored) {} }
            }
        }, "shot-agent");
        t.setDaemon(true);
        t.start();
        Thread a = new Thread(() -> {     // the held attack (T-053): vanilla mines by the held key only with the mouse grabbed, else it drops the progress every client tick; the mark "grabbed" is held while !attack_on, the digging is vanilla's own
            while (true) {
                try {
                    Thread.sleep(50);
                    if (!ATTACK) continue;
                    Minecraft mc = Minecraft.getInstance();
                    if (mc == null) continue;
                    mc.execute(() -> { if (ATTACK && mc.gui.screen() == null) grabbed(mc, true); });
                } catch (Throwable e) { }
            }
        }, "shot-agent-attack");
        a.setDaemon(true);
        a.start();
        Thread u = new Thread(() -> {     // rapid right clicks: one click per RAPID_MS until RAPID_END (vanilla uses every queued click of a frame)
            while (true) {
                try {
                    Thread.sleep(RAPID_MS);
                    if (System.currentTimeMillis() >= RAPID_END) continue;
                    Minecraft mc = Minecraft.getInstance();
                    if (mc != null) mc.execute(() -> KeyMapping.click(mc.options.keyUse.getDefaultKey()));
                } catch (Throwable e) { }
            }
        }, "shot-agent-use");
        u.setDaemon(true);
        u.start();
        Thread g = new Thread(() -> {     // T-051: every client tick of the nearest dragon: ms, its tick, x y z yaw, the box of the head (min x y z), the flap, the player's eyes
            Path out = Paths.get(args).resolve("dragon-log.txt");
            StringBuilder sb = null; int last = -1;
            while (true) {
                try {
                    Thread.sleep(3);
                    if (System.currentTimeMillis() >= DRAGON_END) {
                        if (sb != null) { Files.writeString(out, sb.toString()); sb = null; }
                        Thread.sleep(40); continue;
                    }
                    if (sb == null) { sb = new StringBuilder(); Files.deleteIfExists(out); }
                    Minecraft mc = Minecraft.getInstance();
                    if (mc == null || mc.level == null || mc.player == null) continue;
                    net.minecraft.world.entity.boss.enderdragon.EnderDragon d = null;
                    for (var e : mc.level.entitiesForRendering())
                        if (e instanceof net.minecraft.world.entity.boss.enderdragon.EnderDragon x && (d == null || x.distanceToSqr(mc.player) < d.distanceToSqr(mc.player))) d = x;
                    if (d == null || d.tickCount == last) continue;
                    Thread.sleep(1); last = d.tickCount;
                    var h = d.getSubEntities()[0].getBoundingBox(); var eye = mc.player.getEyePosition();
                    sb.append(String.format(java.util.Locale.ROOT, "%d %d %.3f %.3f %.3f %.2f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %d%n", System.currentTimeMillis(), last, d.getX(), d.getY(), d.getZ(), d.getYRot(),
                        h.minX, h.minY, h.minZ, d.flapTime, eye.x, eye.y, eye.z, d.getPhaseManager().getCurrentPhase().getPhase().getId()));
                } catch (Throwable e) { }
            }
        }, "shot-agent-dragon");
        g.setDaemon(true);
        g.start();
    }
}
