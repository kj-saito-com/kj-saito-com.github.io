package com.example.algo.day5;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：入れ子になった商品カテゴリを、再帰でたどる。
 */
public class CategoryTree {

    /**
     * category と、その下にあるすべてのカテゴリ（子、子の子、…）の、商品の数の合計を返す。
     * category に null は渡せない。階層は100段以内で、合計は int に収まるものとする。
     */
    public int totalItems(Category category) {
        // TODO: 演習2-1 子のカテゴリの分も足す。
        //       1. このカテゴリに直接入っている商品の数から始める
        //       2. 子を1つずつ見て、「その子から下の合計」を足す（子から下の合計も、このメソッドで求められる）
        return category.itemCount();
    }

    /**
     * root と、その下にあるすべてのカテゴリの名前を、画面に出す順に並べて返す。
     * 親のすぐ下に、その子を children の順に並べる。1段深くなるごとに、名前の前に半角の空白を2つ足す。
     * 例：["家電", "  パソコン", "    ノート", "    デスクトップ", "  テレビ"]
     * root に null は渡せない。階層は100段以内とする。
     */
    public List<String> toLines(Category root) {
        List<String> lines = new ArrayList<>();
        addLines(root, 0, lines);
        return lines;
    }

    /** category から下の行を、lines の最後に足す。depth は category の深さ（root が 0） */
    private void addLines(Category category, int depth, List<String> lines) {
        // TODO: 演習2-2 ここを書く。
        //       1. このカテゴリの行を lines に足す。空白は "  ".repeat(depth) で作れる
        //       2. 子を1つずつ見て、その子から下の行を足す（子の深さは、このカテゴリより1つ深い）
    }
}
