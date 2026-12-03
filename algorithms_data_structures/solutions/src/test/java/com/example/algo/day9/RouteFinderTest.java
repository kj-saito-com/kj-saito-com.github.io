package com.example.algo.day9;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 */
class RouteFinderTest {

    /** get が呼ばれた回数を数える Map。limit 回を超えたら、止まらない探索とみなして失敗させる */
    private static class CountingMap extends HashMap<String, List<String>> {
        private static final long serialVersionUID = 1L;
        private final int limit;
        private int count;

        CountingMap(Map<String, List<String>> source, int limit) {
            super(source);
            this.limit = limit;
        }

        @Override
        public List<String> get(Object key) {
            count++;
            if (count > limit) {
                throw new AssertionError("駅が " + size() + " 個しかないのに、行ける駅を " + limit + " 回より多く調べました。"
                        + "キューに入れるときに印を付け、印のある駅は、もう入れないようにします");
            }
            return super.get(key);
        }

        @Override
        public List<String> getOrDefault(Object key, List<String> defaultValue) {
            List<String> value = get(key);
            return value == null ? defaultValue : value;
        }
    }

    /** 1つの駅につき、行ける駅を2回まで調べられる RouteFinder を作る */
    private static RouteFinder finder(Map<String, List<String>> neighbors) {
        return new RouteFinder(new CountingMap(neighbors, neighbors.size() * 2));
    }

    /** ページの図9-1 の路線図。G は、どこともつながっていない */
    private static Map<String, List<String>> pageMap() {
        Map<String, List<String>> map = new HashMap<>();
        map.put("A", List.of("B", "C"));
        map.put("B", List.of("A", "D"));
        map.put("C", List.of("A", "D", "E"));
        map.put("D", List.of("B", "C", "F"));
        map.put("E", List.of("C", "F"));
        map.put("F", List.of("D", "E"));
        map.put("G", List.of());
        return map;
    }

    /** S0 → S1 → S2 → … と、一直線につながった n 個の駅 */
    private static Map<String, List<String>> line(int n) {
        Map<String, List<String>> map = new HashMap<>();
        for (int i = 0; i < n; i++) {
            map.put("S" + i, i + 1 < n ? List.of("S" + (i + 1)) : List.of());
        }
        return map;
    }

    /** 向きのあるつながりを、でたらめに作る */
    private static Map<String, List<String>> randomMap(Random random, int n, int edges) {
        Map<String, List<String>> map = new HashMap<>();
        for (int i = 0; i < n; i++) {
            map.put("S" + i, new ArrayList<>());
        }
        for (int i = 0; i < edges; i++) {
            List<String> list = map.get("S" + random.nextInt(n));
            String to = "S" + random.nextInt(n);
            if (!list.contains(to)) {
                list.add(to);
            }
        }
        return map;
    }

    /** 確かめるための答え：from からの回数を、変わらなくなるまで、全部のつながりで小さくし続ける（遅いが、探索とは別の方法） */
    private static Map<String, Integer> expectedMoves(Map<String, List<String>> map, String from) {
        Map<String, Integer> moves = new HashMap<>();
        moves.put(from, 0);
        boolean changed = true;
        while (changed) {
            changed = false;
            for (Map.Entry<String, List<String>> entry : map.entrySet()) {
                Integer current = moves.get(entry.getKey());
                if (current == null) {
                    continue;
                }
                for (String next : entry.getValue()) {
                    Integer old = moves.get(next);
                    if (old == null || current + 1 < old) {
                        moves.put(next, current + 1);
                        changed = true;
                    }
                }
            }
        }
        return moves;
    }

    /** route が、つながった駅を順に通って from から to へ行く、moves 回の道順であることを確かめる */
    private static void assertRoute(Map<String, List<String>> map, String from, String to, int moves, List<String> route) {
        assertEquals(moves + 1, route.size(), from + " から " + to + " への道順の駅の数が違います：" + route);
        assertEquals(from, route.get(0), "道順は、出発する駅から始まります");
        assertEquals(to, route.get(route.size() - 1), "道順は、着く駅で終わります");
        for (int i = 1; i < route.size(); i++) {
            assertTrue(map.get(route.get(i - 1)).contains(route.get(i)), () -> "つながっていない駅へ進んでいます：" + route);
        }
    }

    @Test
    @DisplayName("回数：遠回りの道があっても、一番少ない回数になる")
    void movesShortest() {
        RouteFinder finder = finder(pageMap());
        assertEquals(1, finder.fewestMoves("A", "B"));
        assertEquals(2, finder(pageMap()).fewestMoves("A", "E"));
        assertEquals(3, finder(pageMap()).fewestMoves("A", "F"));
    }

    @Test
    @DisplayName("回数：同じ駅なら 0")
    void movesSameStation() {
        assertEquals(0, finder(pageMap()).fewestMoves("A", "A"));
        assertEquals(0, finder(pageMap()).fewestMoves("G", "G"));
    }

    @Test
    @DisplayName("回数：着けなければ -1（輪になったつながりがあっても、止まる）")
    void movesUnreachable() {
        assertEquals(-1, finder(pageMap()).fewestMoves("A", "G"));
        assertEquals(-1, finder(pageMap()).fewestMoves("G", "A"));
    }

    @Test
    @DisplayName("回数：一方通行なら、行きと帰りで違う")
    void movesOneWay() {
        // X → Y → Z → X の順にだけ進める
        Map<String, List<String>> map = Map.of("X", List.of("Y"), "Y", List.of("Z"), "Z", List.of("X"));
        assertEquals(1, finder(map).fewestMoves("X", "Y"));
        assertEquals(2, finder(map).fewestMoves("Y", "X"));
    }

    @Test
    @DisplayName("回数：道順が 2の40乗 通りあっても、駅を2回ずつ調べるまでに終わる")
    void movesManyRoutes() {
        // L0 → (M0a, M0b) → L1 → (M1a, M1b) → L2 → …
        Map<String, List<String>> map = new HashMap<>();
        for (int i = 0; i < 40; i++) {
            map.put("L" + i, List.of("M" + i + "a", "M" + i + "b"));
            map.put("M" + i + "a", List.of("L" + (i + 1)));
            map.put("M" + i + "b", List.of("L" + (i + 1)));
        }
        map.put("L40", List.of());
        assertEquals(80, finder(map).fewestMoves("L0", "L40"));
    }

    @Test
    @DisplayName("回数：でたらめなつながり200通りで、別の方法で求めた答えと同じになる")
    void movesRandom() {
        Random random = new Random(9);
        for (int i = 0; i < 200; i++) {
            Map<String, List<String>> map = randomMap(random, 12, 18);
            Map<String, Integer> expected = expectedMoves(map, "S0");
            for (String to : map.keySet()) {
                assertEquals(expected.getOrDefault(to, -1), finder(map).fewestMoves("S0", to), "S0 から " + to + "：" + map);
            }
        }
    }

    @Test
    @DisplayName("回数：一直線につながった10万駅でも、3秒以内に終わる")
    void movesLongLine() {
        Map<String, List<String>> map = line(100_000);
        int moves = assertTimeoutPreemptively(Duration.ofSeconds(3), () -> finder(map).fewestMoves("S0", "S99999"),
                "3秒以内に終わりませんでした。訪問済みかどうかを、List で先頭から探していないか見直してください");
        assertEquals(99_999, moves);
    }

    @Test
    @DisplayName("道順：一番少ない回数の道順を、通る順に返す")
    void routeShortest() {
        assertEquals(List.of("A", "C", "E"), finder(pageMap()).route("A", "E"));
        assertRoute(pageMap(), "A", "F", 3, finder(pageMap()).route("A", "F"));
        assertRoute(pageMap(), "F", "A", 3, finder(pageMap()).route("F", "A"));
    }

    @Test
    @DisplayName("道順：同じ駅なら、その駅だけ")
    void routeSameStation() {
        assertEquals(List.of("A"), finder(pageMap()).route("A", "A"));
        assertEquals(List.of("G"), finder(pageMap()).route("G", "G"));
    }

    @Test
    @DisplayName("道順：着けなければ、0件のリスト")
    void routeUnreachable() {
        assertEquals(List.of(), finder(pageMap()).route("A", "G"));
        // 着けないときも、呼び出した側で足せる、新しいリストを返す。同じ RouteFinder でもう一度探しても、0件になる
        RouteFinder finder = finder(pageMap());
        List<String> route = finder.route("G", "A");
        assertEquals(List.of(), route);
        route.add("X");
        assertEquals(List.of(), finder.route("G", "A"), "前に返したリストを、使い回しています");
    }

    @Test
    @DisplayName("道順：でたらめなつながり200通りで、つながった駅だけを通り、回数も一番少ない")
    void routeRandom() {
        Random random = new Random(99);
        for (int i = 0; i < 200; i++) {
            Map<String, List<String>> map = randomMap(random, 12, 18);
            for (Map.Entry<String, Integer> entry : expectedMoves(map, "S0").entrySet()) {
                List<String> route = finder(map).route("S0", entry.getKey());
                assertRoute(map, "S0", entry.getKey(), entry.getValue(), route);
            }
        }
    }

    @Test
    @DisplayName("道順：一直線につながった10万駅でも、3秒以内に終わる")
    void routeLongLine() {
        Map<String, List<String>> map = line(100_000);
        List<String> route = assertTimeoutPreemptively(Duration.ofSeconds(3), () -> finder(map).route("S0", "S99999"),
                "3秒以内に終わりませんでした。駅ごとに、道順のリストを写していないか見直してください");
        assertRoute(map, "S0", "S99999", 99_999, route);
    }
}
