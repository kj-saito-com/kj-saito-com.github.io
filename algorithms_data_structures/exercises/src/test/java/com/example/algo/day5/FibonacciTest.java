package com.example.algo.day5;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習4のテスト（このファイルは変更しない）。
 * 速さは、時間ではなく、再帰のメソッドが呼び出された回数で確かめる（どのパソコンでも同じ回数になるため）。
 */
class FibonacciTest {

    private final Fibonacci fibonacci = new Fibonacci();

    @Test
    @DisplayName("fast は、0番目から10番目までを正しく求める")
    void firstValues() {
        long[] expected = {0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55};
        for (int n = 0; n < expected.length; n++) {
            assertEquals(expected[n], fibonacci.fast(n), n + "番目の値が違います");
        }
    }

    @Test
    @DisplayName("fast の結果は、slow と同じになる")
    void sameAsSlow() {
        for (int n = 0; n <= 20; n++) {
            assertEquals(fibonacci.slow(n), fibonacci.fast(n), n + "番目の値が違います");
        }
    }

    @Test
    @DisplayName("n が範囲の外（slow は 0〜45、fast は 0〜92 の外）なら IllegalArgumentException")
    void outOfRange() {
        assertThrows(IllegalArgumentException.class, () -> fibonacci.slow(-1));
        assertThrows(IllegalArgumentException.class, () -> fibonacci.slow(46));
        assertThrows(IllegalArgumentException.class, () -> fibonacci.fast(-1));
        assertThrows(IllegalArgumentException.class, () -> fibonacci.fast(93));
    }

    @Test
    @DisplayName("fast(30) の呼び出しは、60回までに収まる（同じ計算を繰り返さない）")
    void fewCalls() {
        assertEquals(832_040, fibonacci.fast(30));
        long calls = fibonacci.calls();
        assertTrue(calls >= 30, "呼び出しの回数が " + calls
                + " 回しかありません。fibFast の1行目の calls++ を消していないか見直してください");
        assertTrue(calls <= 60, "呼び出しが " + calls
                + " 回ありました。計算する前に memo を調べているか、求めた結果を memo に入れてから返しているかを見直してください");
        // 回数が収まっていれば、式のとおりの再帰では終わらない92番目も、すぐに求められる
        assertEquals(7_540_113_804_746_346_429L, fibonacci.fast(92), "92番目の値が違います。途中の計算を int でしていないか見直してください");
    }
}
