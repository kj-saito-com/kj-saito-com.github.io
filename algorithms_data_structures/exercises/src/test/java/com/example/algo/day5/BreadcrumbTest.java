package com.example.algo.day5;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashMap;
import java.util.Map;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class BreadcrumbTest {

    private final Breadcrumb breadcrumb = new Breadcrumb();

    @Test
    @DisplayName("一番上のカテゴリは、自分の名前だけになる")
    void top() {
        Map<String, CategoryRow> rows = rows(new CategoryRow("C1", null, "家電"));
        assertEquals("家電", breadcrumb.path("C1", rows));
    }

    @Test
    @DisplayName("一番上のカテゴリから順に、名前をつなぐ")
    void fromTop() {
        Map<String, CategoryRow> rows = rows(
                new CategoryRow("C1", null, "家電"),
                new CategoryRow("C2", "C1", "パソコン"),
                new CategoryRow("C3", "C2", "ノート"));
        assertEquals("家電 > パソコン > ノート", breadcrumb.path("C3", rows));
    }

    @Test
    @DisplayName("名前が同じでも、ID が違えば別のカテゴリとして扱う")
    void sameName() {
        Map<String, CategoryRow> rows = rows(
                new CategoryRow("C1", null, "その他"),
                new CategoryRow("C2", "C1", "その他"));
        assertEquals("その他 > その他", breadcrumb.path("C2", rows));
    }

    @Test
    @DisplayName("2回続けて呼んでも、同じ結果になる")
    void calledTwice() {
        Map<String, CategoryRow> rows = rows(
                new CategoryRow("C1", null, "家電"),
                new CategoryRow("C2", "C1", "パソコン"));
        assertEquals("家電 > パソコン", breadcrumb.path("C2", rows));
        assertEquals("家電 > パソコン", breadcrumb.path("C2", rows));
    }

    @Test
    @DisplayName("循環していなければ、100段あっても道のりを作れる")
    void deep() {
        Map<String, CategoryRow> rows = rows(new CategoryRow("C1", null, "1"));
        StringBuilder expected = new StringBuilder("1");
        for (int i = 2; i <= 100; i++) {
            rows.put("C" + i, new CategoryRow("C" + i, "C" + (i - 1), String.valueOf(i)));
            expected.append(" > ").append(i);
        }
        assertEquals(expected.toString(), breadcrumb.path("C100", rows));
    }

    @Test
    @DisplayName("カテゴリや、その親が見つからなければ IllegalStateException")
    void notFound() {
        Map<String, CategoryRow> rows = rows(new CategoryRow("C2", "C1", "パソコン"));
        assertFailsWithId("C9", "C9", rows, "見つからないカテゴリの ID");
        assertFailsWithId("C1", "C2", rows, "見つからないカテゴリの ID");
    }

    @Test
    @DisplayName("自分が自分の親になっていたら IllegalStateException")
    void ownParent() {
        Map<String, CategoryRow> rows = rows(new CategoryRow("C1", "C1", "家電"));
        assertFailsWithId("C1", "C1", rows, "もう一度来たカテゴリの ID");
    }

    @Test
    @DisplayName("2つのカテゴリが、互いに相手の親になっていたら IllegalStateException")
    void cycle() {
        Map<String, CategoryRow> rows = rows(
                new CategoryRow("C1", "C2", "家電"),
                new CategoryRow("C2", "C1", "パソコン"));
        assertFailsWithId("C1", "C1", rows, "もう一度来たカテゴリの ID");
    }

    @Test
    @DisplayName("たどった先の親どうしが循環しているときも IllegalStateException")
    void cycleAbove() {
        // C3 から始めると、C3 には戻らず、C1 と C2 の間をまわり続ける
        Map<String, CategoryRow> rows = rows(
                new CategoryRow("C1", "C2", "家電"),
                new CategoryRow("C2", "C1", "パソコン"),
                new CategoryRow("C3", "C2", "ノート"));
        assertFailsWithId("C2", "C3", rows, "もう一度来たカテゴリの ID");
    }

    /** startId から始めると IllegalStateException になり、メッセージに expectedId が入っていることを確かめる */
    private void assertFailsWithId(String expectedId, String startId, Map<String, CategoryRow> rows, String what) {
        IllegalStateException e = assertThrows(IllegalStateException.class, () -> breadcrumb.path(startId, rows));
        assertTrue(String.valueOf(e.getMessage()).contains(expectedId),
                "例外のメッセージに、" + what + "（" + expectedId + "）を入れてください。今のメッセージ：" + e.getMessage());
    }

    private static Map<String, CategoryRow> rows(CategoryRow... rows) {
        Map<String, CategoryRow> byId = new HashMap<>();
        for (CategoryRow row : rows) {
            byId.put(row.id(), row);
        }
        return byId;
    }
}
