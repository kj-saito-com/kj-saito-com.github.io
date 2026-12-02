package com.example.algo.day1;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.LinkedList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習4（発展）のテスト（このファイルは変更しない）。
 */
class CsvJoinerTest {

    private final CsvJoiner joiner = new CsvJoiner();

    @Test
    @DisplayName("カンマでつなぐ")
    void joinsWithComma() {
        assertEquals("a,b,c", joiner.join(List.of("a", "b", "c")));
    }

    @Test
    @DisplayName("1個なら、カンマを付けない")
    void single() {
        assertEquals("a", joiner.join(List.of("a")));
    }

    @Test
    @DisplayName("0個なら、空の文字列を返す")
    void empty() {
        assertEquals("", joiner.join(List.of()));
    }

    @Test
    @DisplayName("1,000個で、joinSlow と同じ結果になる")
    void sameAsSlowVersion() {
        List<String> words = SampleData.words(1_000);
        assertEquals(joiner.joinSlow(words), joiner.join(words));
    }

    @Test
    @DisplayName("10万個でも1秒以内に終わる")
    void fastEnough() {
        List<String> words = SampleData.words(100_000);
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> joiner.join(words),
                "1秒以内に終わりませんでした。文字列をつなぐたびに、全体がコピーされていないか見直してください");
    }

    @Test
    @DisplayName("LinkedList で渡された10万個でも1秒以内に終わる")
    void fastEnoughWithLinkedList() {
        List<String> words = new LinkedList<>(SampleData.words(100_000));
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> joiner.join(words),
                "1秒以内に終わりませんでした。LinkedList の get(i) は、毎回近いほうの端からたどり直します。拡張 for 文で回してください");
    }
}
