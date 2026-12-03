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
        int left = 0;                  // まだ調べていない範囲の先頭
        int right = products.size();   // まだ調べていない範囲の、最後の次
        while (left < right) {
            int mid = left + (right - left) / 2;
            int result = products.get(mid).code().compareTo(code);
            if (result == 0) {
                return mid;
            }
            if (result < 0) {
                left = mid + 1;        // mid までは、全部 code より小さい
            } else {
                right = mid;           // mid から後ろは、全部 code より大きい
            }
        }
        return -1;
    }
}
