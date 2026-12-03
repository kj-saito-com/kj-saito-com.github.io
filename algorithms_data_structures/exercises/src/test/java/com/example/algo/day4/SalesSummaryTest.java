package com.example.algo.day4;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class SalesSummaryTest {

    @Test
    @DisplayName("演習3-1：店舗と商品が同じなら、別のインスタンスでも equals が true で、hashCode も同じ")
    void sameKey() {
        SalesKey a = new SalesKey("S01", "P001");
        // new String(…) で、文字は同じだが別のインスタンスの文字列を渡す
        SalesKey b = new SalesKey(new String("S01"), new String("P001"));
        assertEquals(a, b, "equals を書き、中の文字列は == ではなく equals で比べます");
        assertEquals(a.hashCode(), b.hashCode(), "equals が true なら、hashCode も同じ値にします");
    }

    @Test
    @DisplayName("演習3-1：店舗か商品のどちらかが違えば、別のキー")
    void differentKey() {
        SalesKey key = new SalesKey("S01", "P001");
        assertNotEquals(key, new SalesKey("S02", "P001"));
        assertNotEquals(key, new SalesKey("S01", "P002"));
        // 相手が null や、ほかの型でも、例外にせず false を返す
        assertNotEquals(key, null);
        assertNotEquals(key, "S01/P001");
    }

    @Test
    @DisplayName("演習3-1：hashCode は、Objects.hash で店舗と商品の両方から計算する")
    void hashCodeFromBothFields() {
        String message = "hashCode は Objects.hash(storeId, productCode) で計算してください";
        assertEquals(Objects.hash("S01", "P001"), new SalesKey("S01", "P001").hashCode(), message);
        assertEquals(Objects.hash("S02", "P001"), new SalesKey("S02", "P001").hashCode(), message);
        assertEquals(Objects.hash("S01", "P002"), new SalesKey("S01", "P002").hashCode(), message);
    }

    @Test
    @DisplayName("店舗コードと商品コードに null は渡せない（NullPointerException）")
    void rejectsNull() {
        assertThrows(NullPointerException.class, () -> new SalesKey(null, "P001"));
        assertThrows(NullPointerException.class, () -> new SalesKey("S01", null));
    }

    @Test
    @DisplayName("演習3-1：同じ店舗と商品の売上が、1つに合計される")
    void sumsSameKey() {
        List<Sale> sales = List.of(
                new Sale("S01", "P001", 100),
                new Sale("S01", "P002", 200),
                new Sale("S01", "P001", 300),
                new Sale("S02", "P001", 400));
        Map<SalesKey, Long> totals = new SalesSummary().totalByKey(sales);
        assertEquals(3, totals.size(), "店舗と商品の組は3つです");
        // 引くときは、新しく作ったキーを使う
        assertEquals(400L, totals.get(new SalesKey("S01", "P001")));
        assertEquals(200L, totals.get(new SalesKey("S01", "P002")));
        assertEquals(400L, totals.get(new SalesKey("S02", "P001")));
    }

    @Test
    @DisplayName("演習3-1：合計が int の上限（約21億）を超えても、正しく合計される")
    void sumsBeyondInt() {
        List<Sale> sales = List.of(
                new Sale("S01", "P001", 1_200_000_000),
                new Sale("S01", "P001", 1_200_000_000));
        Map<SalesKey, Long> totals = new SalesSummary().totalByKey(sales);
        assertEquals(2_400_000_000L, totals.get(new SalesKey("S01", "P001")));
    }

    @Test
    @DisplayName("演習3-2：最初に出てきた組から順に並ぶ")
    void keepsFirstAppearanceOrder() {
        List<Sale> sales = new ArrayList<>();
        List<String> expected = new ArrayList<>();
        for (int i = 20; i >= 1; i--) {
            String storeId = String.format("S%02d", i % 3 + 1);
            String productCode = String.format("P%03d", i);
            sales.add(new Sale(storeId, productCode, 100));
            expected.add(storeId + "/" + productCode);
        }
        // 最初の組がもう一度売れても、並び順は変わらない
        sales.add(new Sale(sales.get(0).storeId(), sales.get(0).productCode(), 100));

        List<String> actual = new ArrayList<>();
        for (SalesKey key : new SalesSummary().totalByKey(sales).keySet()) {
            actual.add(key.getStoreId() + "/" + key.getProductCode());
        }
        assertEquals(expected, actual, "sales に最初に出てきた順に並んでいません。入れた順を覚えている Map を使ってください");
    }

    @Test
    @DisplayName("売上が空なら、空の Map を返す")
    void empty() {
        assertTrue(new SalesSummary().totalByKey(List.of()).isEmpty());
    }
}
