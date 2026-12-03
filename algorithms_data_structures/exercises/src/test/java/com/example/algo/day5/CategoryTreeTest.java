package com.example.algo.day5;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 */
class CategoryTreeTest {

    private final CategoryTree tree = new CategoryTree();

    // 家電（直接入っている商品は1個）
    //   パソコン（2個）
    //     ノート（30個）
    //     デスクトップ（10個）
    //   テレビ（5個）
    private final Category note = new Category("ノート", 30, List.of());
    private final Category desktop = new Category("デスクトップ", 10, List.of());
    private final Category pc = new Category("パソコン", 2, List.of(note, desktop));
    private final Category tv = new Category("テレビ", 5, List.of());
    private final Category appliances = new Category("家電", 1, List.of(pc, tv));

    @Test
    @DisplayName("2-1：子がなければ、自分の商品の数だけを返す")
    void totalOfLeaf() {
        assertEquals(5, tree.totalItems(tv));
    }

    @Test
    @DisplayName("2-1：子の商品の数も足す")
    void totalWithChildren() {
        assertEquals(42, tree.totalItems(pc));
    }

    @Test
    @DisplayName("2-1：子の子の商品の数も足す")
    void totalWithGrandchildren() {
        assertEquals(48, tree.totalItems(appliances));
    }

    @Test
    @DisplayName("2-1：100段の入れ子でも、全部の商品の数を足す")
    void totalOfDeepTree() {
        Category category = new Category("カテゴリ100", 1, List.of());
        for (int i = 99; i >= 1; i--) {
            category = new Category("カテゴリ" + i, 1, List.of(category));
        }
        assertEquals(100, tree.totalItems(category));
    }

    @Test
    @DisplayName("2-1：2回続けて呼んでも、同じ合計になる")
    void totalTwice() {
        assertEquals(42, tree.totalItems(pc));
        assertEquals(42, tree.totalItems(pc));
    }

    @Test
    @DisplayName("2-2：子がなければ、自分の名前の1行だけを返す")
    void linesOfLeaf() {
        assertEquals(List.of("テレビ"), tree.toLines(tv));
    }

    @Test
    @DisplayName("2-2：親のすぐ下に子を並べ、1段深くなるごとに空白を2つ足す")
    void linesOfTree() {
        assertEquals(List.of(
                "家電",
                "  パソコン",
                "    ノート",
                "    デスクトップ",
                "  テレビ"), tree.toLines(appliances));
    }

    @Test
    @DisplayName("2-2：4段目、5段目のカテゴリも並べる")
    void linesOfDeepTree() {
        Category level5 = new Category("5段目", 1, List.of());
        Category level4 = new Category("4段目", 1, List.of(level5));
        Category level3 = new Category("3段目", 1, List.of(level4));
        Category level2 = new Category("2段目", 1, List.of(level3));
        Category level1 = new Category("1段目", 1, List.of(level2));
        assertEquals(List.of(
                "1段目",
                "  2段目",
                "    3段目",
                "      4段目",
                "        5段目"), tree.toLines(level1));
    }

    @Test
    @DisplayName("2-2：途中のカテゴリから始めると、そのカテゴリが空白なしになる")
    void linesFromMiddle() {
        assertEquals(List.of("パソコン", "  ノート", "  デスクトップ"), tree.toLines(pc));
    }
}
