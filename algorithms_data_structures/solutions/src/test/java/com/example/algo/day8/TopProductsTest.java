package com.example.algo.day8;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Random;
import java.util.Set;
import java.util.TreeSet;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3-2 のテスト（このファイルは変更しない）。
 */
class TopProductsTest {

    private final TopProducts topProducts = new TopProducts();

    /** 売上が amounts の商品のリスト。商品コードは、先頭から順に P1, P2, P3, … */
    private static List<ProductSales> sales(int... amounts) {
        List<ProductSales> sales = new ArrayList<>();
        for (int amount : amounts) {
            sales.add(new ProductSales("P" + (sales.size() + 1), amount));
        }
        return sales;
    }

    private List<String> topCodes(List<ProductSales> sales, int k) {
        return topProducts.top(sales, k).stream().map(ProductSales::productCode).toList();
    }

    @Test
    @DisplayName("中身：売上の大きい3件が選ばれる（順番は問わない）")
    void contents() {
        List<ProductSales> sales = sales(300, 900, 100, 700, 500, 800, 200);
        assertEquals(Set.of("P2", "P6", "P4"), new TreeSet<>(topCodes(sales, 3)));
    }

    @Test
    @DisplayName("中身：k が1なら、売上が一番大きい1件が選ばれる")
    void best() {
        assertEquals(List.of("P2"), topCodes(sales(300, 900, 100, 700), 1));
    }

    @Test
    @DisplayName("順番：売上の大きい順に並ぶ")
    void inOrder() {
        List<ProductSales> sales = sales(300, 900, 100, 700, 500, 800, 200);
        assertEquals(List.of("P2", "P6", "P4", "P5", "P1"), topCodes(sales, 5));
    }

    @Test
    @DisplayName("順番：売上が同じなら、商品コードの小さいほうが上の順位になる")
    void tie() {
        assertEquals(List.of("P5", "P1", "P2"), topCodes(sales(500, 500, 500, 500, 900), 3));
    }

    @Test
    @DisplayName("順番：k 件より少なければ、全部が売上の大きい順に並ぶ")
    void fewerThanK() {
        assertEquals(List.of("P1", "P3", "P4", "P2"), topCodes(sales(400, 100, 300, 200), 10));
    }

    @Test
    @DisplayName("順番：1万件の上位100件が、全部を並べたときの先頭100件と同じになる")
    void sameAsSort() {
        List<ProductSales> sales = new ArrayList<>();
        for (int i = 0; i < 10_000; i++) {
            sales.add(new ProductSales(String.format("P%05d", i), i));
        }
        // 売上の大きい順に、先頭から100件
        List<ProductSales> expected = new ArrayList<>(sales.subList(9_900, 10_000));
        Collections.reverse(expected);
        Collections.shuffle(sales, new Random(1));
        assertEquals(expected, topProducts.top(sales, 100));
    }

    /** 入っている件数の最大を記録するキュー */
    private static class RecordingQueue extends PriorityQueue<ProductSales> {
        private static final long serialVersionUID = 1L;
        private int maxSize;

        RecordingQueue(Comparator<ProductSales> order) {
            super(order);
        }

        @Override
        public boolean offer(ProductSales item) {
            boolean added = super.offer(item);
            maxSize = Math.max(maxSize, size());
            return added;
        }
    }

    @Test
    @DisplayName("持つ件数：1,000件から上位10件を求めるとき、キューに入っているのは多くても11件")
    void holdsFewItems() {
        List<RecordingQueue> queues = new ArrayList<>();
        TopProducts recording = new TopProducts() {
            @Override
            PriorityQueue<ProductSales> newQueue(Comparator<ProductSales> order) {
                RecordingQueue queue = new RecordingQueue(order);
                queues.add(queue);
                return queue;
            }
        };
        List<ProductSales> sales = new ArrayList<>();
        for (int i = 0; i < 1_000; i++) {
            sales.add(new ProductSales(String.format("P%05d", i), i));
        }
        Collections.shuffle(sales, new Random(1));
        assertEquals(10, recording.top(sales, 10).size());
        assertEquals(1, queues.size(), "キューは、newQueue で1つだけ作ります");
        int maxSize = queues.get(0).maxSize;
        assertTrue(maxSize == 10 || maxSize == 11, "キューに入っていた件数の最大が " + maxSize + " 件でした。"
                + "1件ずつ入れて、10件を超えたら1件取り出します");
    }

    @Test
    @DisplayName("k が0か、売上が0件なら、0件のリストが返る")
    void empty() {
        assertEquals(List.of(), topProducts.top(sales(300, 900), 0));
        assertEquals(List.of(), topProducts.top(List.of(), 3));
    }

    @Test
    @DisplayName("渡したリストは、書き換えられない")
    void keepsOriginal() {
        List<ProductSales> sales = sales(300, 900, 100);
        List<ProductSales> before = List.copyOf(sales);
        topProducts.top(sales, 2);
        assertEquals(before, sales);
    }
}
