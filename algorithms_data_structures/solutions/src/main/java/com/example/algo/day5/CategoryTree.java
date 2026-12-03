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
        int total = category.itemCount();
        // 子がなければ、ループは1回もまわらず、自分の数だけを返す（終了条件）
        for (Category child : category.children()) {
            total += totalItems(child);
        }
        return total;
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
        // 子より先に自分の行を足すので、親が子の上に並ぶ
        lines.add("  ".repeat(depth) + category.name());
        for (Category child : category.children()) {
            addLines(child, depth + 1, lines);
        }
    }
}
