package com.example.objmem.day8;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class ProductSearchTest {

    private static final int MAX = ProductSearch.MAX_SIZE;

    private final ProductDao dao = new ProductDao();
    private final ProductSearch search = new ProductSearch(dao);

    /** 「商品1」から「商品count」まで、違う言葉で検索する。 */
    private void searchMany(int count) {
        for (int i = 1; i <= count; i++) {
            search.find("商品" + i);
        }
    }

    /** keyword で検索したときに、データベースを読んだ回数を返す。 */
    private int readsFor(String keyword) {
        int before = dao.getReadCount();
        assertEquals(new Product(keyword + " 1", 100), search.find(keyword).get(0), "検索結果が違います");
        return dao.getReadCount() - before;
    }

    @Test
    @DisplayName("上限は100種類")
    void maxSize() {
        assertEquals(100, MAX);
    }

    @Test
    @DisplayName("同じ言葉の2回目の検索は、データベースを読まない")
    void secondSearchUsesCache() {
        assertEquals(1, readsFor("ノート"));
        assertEquals(0, readsFor("ノート"), "2回目も、データベースを読んでいます。キャッシュが使われていません");
    }

    @Test
    @DisplayName("上限ちょうどまでは、全部取っておく")
    void keepsUntilMax() {
        searchMany(MAX);
        assertEquals(MAX, search.cacheSize());
        for (int i = 1; i <= MAX; i++) {
            assertEquals(0, readsFor("商品" + i), "上限を超えていないのに、「商品" + i + "」が取り除かれています");
        }
    }

    @Test
    @DisplayName("何種類検索しても、上限を超えない")
    void neverExceedsMax() {
        searchMany(MAX * 10);
        assertEquals(MAX, search.cacheSize(), "キャッシュの件数が、上限と違います");
    }

    @Test
    @DisplayName("上限を超えたら、いちばん前に検索したものを1つだけ取り除く")
    void removesOldest() {
        searchMany(MAX + 1);
        assertEquals(MAX, search.cacheSize(), "上限を超えた直後の件数が、上限と違います。取り除くのは、1つだけです");
        assertEquals(0, readsFor("商品" + (MAX + 1)), "検索したばかりの言葉が、取っておかれていません");
        assertEquals(0, readsFor("商品2"), "取り除くのは、1つだけです");
        assertEquals(1, readsFor("商品1"), "いちばん前に検索した「商品1」が、残っています");
    }

    @Test
    @DisplayName("前に入れたものでも、最近検索されていれば残る")
    void keepsRecentlyUsed() {
        searchMany(MAX);
        search.find("商品1");
        search.find("新しい商品");
        assertTrue(search.cacheSize() <= MAX, "キャッシュの件数が、上限を超えています");
        assertEquals(0, readsFor("商品1"), "さっき検索したばかりの「商品1」が、取り除かれています。入れた順ではなく、使った順で選んでください");
        assertEquals(1, readsFor("商品2"), "最後に検索されてから、いちばん時間がたった「商品2」が、残っています");
    }
}
