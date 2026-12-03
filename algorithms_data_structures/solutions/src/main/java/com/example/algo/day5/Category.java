package com.example.algo.day5;

import java.util.List;
import java.util.Objects;

/**
 * 商品カテゴリ1つ。子のカテゴリを持ち、入れ子になる。演習2で使う（このファイルは変更しない）。
 * children は null にならない。子がないカテゴリでは、空のリストになる。
 *
 * @param name      カテゴリ名
 * @param itemCount このカテゴリに直接入っている商品の数（子のカテゴリの商品は含まない）
 * @param children  子のカテゴリ（表示する順に並んでいる）
 */
public record Category(String name, int itemCount, List<Category> children) {

    /** null は渡せない（NullPointerException を投げる）。渡されたリストは写しを取るので、あとから子は変わらない */
    public Category {
        Objects.requireNonNull(name, "カテゴリ名に null は渡せません");
        children = List.copyOf(children);
    }
}
