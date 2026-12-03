package com.example.algo.day6;

import java.util.List;

/**
 * 演習2：商品コードの順に並んだ一覧から、商品を探す。
 */
public class ProductFinder {

    /**
     * 商品コードが code の商品の添字を返す。なければ -1 を返す（線形探索。このメソッドは変更しない）。
     * 先頭から1件ずつ比べるので、並んでいない一覧でも使えるが、最悪 n 件と比べる。
     */
    public int indexOfSlow(List<Product> products, String code) {
        int index = 0;
        for (Product product : products) {
            if (product.code().equals(code)) {
                return index;
            }
            index++;
        }
        return -1;
    }

    /**
     * indexOfSlow と同じ結果を、二分探索で返す。
     *
     * @param products 商品の一覧。商品コードの小さい順（String の compareTo の順）に並んでいて、商品コードは重ならない。
     *                 ArrayList のように、get(i) が O(1) のリストを渡す。読むだけで、書き換えない。null は渡せない
     * @param code     探す商品コード（null は渡せない）
     * @return 商品コードが code の商品の添字。なければ -1
     */
    public int indexOf(List<Product> products, String code) {
        // TODO: 演習2 ここを書き換えて、二分探索にする（標準の binarySearch は使わずに、自分で書く）。
        //       今は indexOfSlow をそのまま呼んでいるので、結果は正しいが、先頭から1件ずつ比べている。
        //       1. まだ調べていない範囲を、left 以上 right 未満で表す。最初は一覧の全体
        //       2. 範囲が空になるまで、真ん中の商品コードと code を比べ、範囲を半分にする
        //       ヒント：a.compareTo(b) は、a が b より小さければ負の数、同じなら 0、大きければ正の数を返す。
        return indexOfSlow(products, code);
    }
}
