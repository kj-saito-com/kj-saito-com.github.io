package com.example.algo.day9;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class JobOrderTest {

    private final JobOrder jobOrder = new JobOrder();

    /** order に、すべてのジョブが1回ずつあり、どのジョブも前提のあとに並んでいることを確かめる */
    private static void assertOrder(Map<String, List<String>> prerequisites, List<String> order) {
        assertEquals(prerequisites.size(), order.size(), "ジョブの数が違います");
        Set<String> finished = new HashSet<>();
        for (String job : order) {
            for (String prerequisite : prerequisites.get(job)) {
                assertTrue(finished.contains(prerequisite),
                        job + " が、前提の " + prerequisite + " より先に動いています");
            }
            assertTrue(finished.add(job), job + " が2回並んでいます");
        }
    }

    @Test
    @DisplayName("順番：前提が1つずつなら、その順に並ぶ")
    void chain() {
        Map<String, List<String>> jobs = Map.of("集計", List.of("取込"), "取込", List.of(), "帳票", List.of("集計"));
        assertEquals(List.of("取込", "集計", "帳票"), jobOrder.order(jobs));
    }

    @Test
    @DisplayName("順番：前提が2つあれば、両方が終わってから動く")
    void waitsForAll() {
        // 請求は、取込と集計の両方を待つ。集計は、取込を待つ
        Map<String, List<String>> jobs = Map.of(
                "取込", List.of(), "集計", List.of("単価更新"), "単価更新", List.of("取込"), "請求", List.of("取込", "集計"));
        assertEquals(List.of("取込", "単価更新", "集計", "請求"), jobOrder.order(jobs));
    }

    @Test
    @DisplayName("順番：でたらめな前提200通りで、どのジョブも前提のあとに並ぶ")
    void randomJobs() {
        Random random = new Random(9);
        for (int i = 0; i < 200; i++) {
            // names の前にあるジョブだけを前提にするので、循環しない
            List<String> names = new ArrayList<>();
            for (int k = 0; k < 15; k++) {
                names.add("J" + k);
            }
            Collections.shuffle(names, random);
            Map<String, List<String>> jobs = new HashMap<>();
            for (int k = 0; k < names.size(); k++) {
                List<String> list = new ArrayList<>();
                for (int m = 0; m < k; m++) {
                    if (random.nextInt(4) == 0) {
                        list.add(names.get(m));
                    }
                }
                jobs.put(names.get(k), list);
            }
            assertOrder(jobs, jobOrder.order(jobs));
        }
    }

    @Test
    @DisplayName("順番：前提のないジョブだけでも、0件でもよい")
    void noPrerequisites() {
        Map<String, List<String>> jobs = Map.of("A", List.of(), "B", List.of(), "C", List.of());
        assertOrder(jobs, jobOrder.order(jobs));
        assertEquals(List.of(), jobOrder.order(Map.of()));
    }

    @Test
    @DisplayName("循環：全部のジョブが循環していれば、IllegalStateException")
    void cycle() {
        Map<String, List<String>> jobs = Map.of("A", List.of("C"), "B", List.of("A"), "C", List.of("B"));
        assertThrows(IllegalStateException.class, () -> jobOrder.order(jobs));
        assertThrows(IllegalStateException.class, () -> jobOrder.order(Map.of("A", List.of("A"))));
    }

    @Test
    @DisplayName("循環：動かせるジョブがあっても、一部が循環していれば、IllegalStateException")
    void partialCycle() {
        Map<String, List<String>> jobs = Map.of(
                "取込", List.of(), "集計", List.of("取込", "請求"), "請求", List.of("集計"), "帳票", List.of("取込"));
        assertThrows(IllegalStateException.class, () -> jobOrder.order(jobs));
    }

    @Test
    @DisplayName("10万件のジョブでも、3秒以内に終わる。渡した表は書き換えられない")
    void fastEnough() {
        int n = 100_000;
        Map<String, List<String>> jobs = new HashMap<>();
        for (int i = 0; i < n; i++) {
            jobs.put("J" + i, i == 0 ? List.of() : List.of("J" + (i - 1)));
        }
        Map<String, List<String>> readOnly = Collections.unmodifiableMap(jobs);
        List<String> order = assertTimeoutPreemptively(Duration.ofSeconds(3), () -> jobOrder.order(readOnly),
                "3秒以内に終わりませんでした。1件並べるたびに、全部のジョブを調べ直していないか見直してください");
        assertOrder(jobs, order);
    }
}
