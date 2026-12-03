package com.example.algo.day6;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class PriceHistoryTest {

    private final PriceHistory history = new PriceHistory();

    private final List<PriceRevision> revisions = List.of(
            new PriceRevision(LocalDate.of(2024, 4, 1), 100),
            new PriceRevision(LocalDate.of(2024, 10, 1), 120),
            new PriceRevision(LocalDate.of(2025, 4, 1), 130),
            new PriceRevision(LocalDate.of(2026, 4, 1), 150));

    /** date の日の単価が expected になることを確かめる。get が limit 回を超えたときと、例外になったときも失敗する */
    private void assertPrice(int expected, List<PriceRevision> revisions, LocalDate date, int limit) {
        int actual;
        try {
            actual = history.priceAt(new CountingList<>(revisions, limit), date);
        } catch (IllegalArgumentException e) {
            throw new AssertionError(date + " の単価は " + expected + " 円のはずですが、例外になりました（" + e.getMessage() + "）", e);
        }
        assertEquals(expected, actual, date + " の単価が違います");
    }

    @Test
    @DisplayName("最初の適用開始日より前なら IllegalArgumentException（メッセージに日付が入る）")
    void beforeFirst() {
        IllegalArgumentException e = assertThrows(IllegalArgumentException.class,
                () -> history.priceAt(new CountingList<>(revisions, 100), LocalDate.of(2024, 3, 31)));
        assertTrue(e.getMessage().contains("2024-03-31"), "メッセージに、調べた日付を入れます");
    }

    @Test
    @DisplayName("履歴が空なら IllegalArgumentException（メッセージに日付が入る）")
    void empty() {
        IllegalArgumentException e = assertThrows(IllegalArgumentException.class,
                () -> history.priceAt(List.of(), LocalDate.of(2024, 4, 1)));
        assertTrue(e.getMessage().contains("2024-04-01"), "メッセージに、調べた日付を入れます");
    }

    @Test
    @DisplayName("改定と改定の間の日なら、直前の改定の単価")
    void betweenRevisions() {
        assertPrice(100, revisions, LocalDate.of(2024, 7, 15), 100);
        assertPrice(120, revisions, LocalDate.of(2025, 1, 1), 100);
        assertPrice(130, revisions, LocalDate.of(2025, 12, 31), 100);
    }

    @Test
    @DisplayName("適用開始日の当日なら、その日からの新しい単価")
    void onStartDate() {
        assertPrice(100, revisions, LocalDate.of(2024, 4, 1), 100);
        assertPrice(120, revisions, LocalDate.of(2024, 10, 1), 100);
        assertPrice(130, revisions, LocalDate.of(2025, 4, 1), 100);
        assertPrice(150, revisions, LocalDate.of(2026, 4, 1), 100);
    }

    @Test
    @DisplayName("適用開始日の前日なら、まだ前の単価")
    void dayBeforeStartDate() {
        assertPrice(100, revisions, LocalDate.of(2024, 9, 30), 100);
        assertPrice(120, revisions, LocalDate.of(2025, 3, 31), 100);
        assertPrice(130, revisions, LocalDate.of(2026, 3, 31), 100);
    }

    @Test
    @DisplayName("最後の改定より後の日なら、最後の改定の単価")
    void afterLast() {
        assertPrice(150, revisions, LocalDate.of(2030, 1, 1), 100);
        // 改定が1回だけの履歴
        assertPrice(100, revisions.subList(0, 1), LocalDate.of(2030, 1, 1), 100);
    }

    @Test
    @DisplayName("1万件の履歴でも、get は60回以内で調べる")
    void fewGets() {
        // 2000-01-01 から2日おきに1万回改定し、単価は 1円, 2円, 3円, … と上がる
        LocalDate first = LocalDate.of(2000, 1, 1);
        List<PriceRevision> many = new ArrayList<>();
        for (int i = 0; i < 10_000; i++) {
            many.add(new PriceRevision(first.plusDays(2L * i), i + 1));
        }
        for (int i : new int[] {0, 1, 4_999, 5_000, 9_998, 9_999}) {
            assertPrice(i + 1, many, first.plusDays(2L * i), 60);
            assertPrice(i + 1, many, first.plusDays(2L * i + 1), 60);
        }
    }
}
