package com.example.algo.day9;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習4のテスト（このファイルは変更しない）。
 */
class BoxPlannerTest {

    private final BoxPlanner planner = new BoxPlanner();

    @Test
    @DisplayName("大きい箱から詰めるのが一番よいときは、その数")
    void largestFirstIsBest() {
        int[] sizes = {10, 5, 1};
        assertEquals(1, planner.fewest(sizes, 1));
        assertEquals(1, planner.fewest(sizes, 10));
        assertEquals(6, planner.fewest(sizes, 28));
    }

    @Test
    @DisplayName("大きい箱から詰めないほうがよいときも、一番少ない数")
    void largestFirstIsNotBest() {
        assertEquals(2, planner.fewest(new int[] {4, 3, 1}, 6), "3個入りが2箱です");
        assertEquals(2, planner.fewest(new int[] {25, 20, 1}, 40), "20個入りが2箱です");
    }

    @Test
    @DisplayName("大きい箱から詰めると余りが出るときも、ちょうど詰められれば、その数")
    void largestFirstGetsStuck() {
        assertEquals(2, planner.fewest(new int[] {4, 3}, 6), "3個入りが2箱です");
        assertEquals(3, planner.fewest(new int[] {5, 3}, 9), "3個入りが3箱です");
    }

    @Test
    @DisplayName("0個なら 0。ちょうど詰められなければ -1")
    void zeroAndImpossible() {
        assertEquals(0, planner.fewest(new int[] {4, 3, 1}, 0));
        assertEquals(-1, planner.fewest(new int[] {4, 3}, 5));
        assertEquals(-1, planner.fewest(new int[] {6, 4}, 7));
    }

    @Test
    @DisplayName("いろいろな箱と個数で、すべての詰め方を試す slow と同じになる")
    void sameAsSlow() {
        int[][] sizesList = {{4, 3, 1}, {4, 3}, {7, 5}, {9, 6, 4}, {5, 2}, {3}};
        for (int[] sizes : sizesList) {
            int[] before = sizes.clone();
            for (int count = 0; count <= 25; count++) {
                assertEquals(planner.slow(sizes, count), planner.fewest(sizes, count), count + " 個の答えが違います");
            }
            assertArrayEquals(before, sizes, "渡された配列を書き換えています");
        }
    }

    @Test
    @DisplayName("上限の1,000万個でも、3秒以内に終わる")
    void fastEnough() {
        int boxes = assertTimeoutPreemptively(Duration.ofSeconds(3), () -> planner.fewest(new int[] {9, 4}, 10_000_000),
                "3秒以内に終わりませんでした。同じ個数の答えを、何度も計算していないか見直してください");
        // 9個入りが 1,111,108箱と、4個入りが 7箱
        assertEquals(1_111_115, boxes);
    }
}
