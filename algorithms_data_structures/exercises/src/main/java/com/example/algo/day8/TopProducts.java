package com.example.algo.day8;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;

/**
 * 演習3-2：売上の上位 k 件を求める。
 */
public class TopProducts {

    /** 報告書に載せる順：売上の大きい順。同じなら、商品コードの小さい順（この Comparator は変更しない） */
    private static final Comparator<ProductSales> BEST_FIRST =
            Comparator.comparingInt(ProductSales::amount).reversed()
                    .thenComparing(ProductSales::productCode);

    /**
     * order で一番前に来るものが先に出る、空のキューを作る。
     * 途中で何件持っているかをテストで確かめるために、分けてある（このメソッドは変更しない）
     */
    PriorityQueue<ProductSales> newQueue(Comparator<ProductSales> order) {
        return new PriorityQueue<>(order);
    }

    /**
     * 売上の上位 k 件を、報告書に載せる順に並べた新しいリストで返す。k 件より少なければ、全部を返す。
     * 渡されたリストは書き換えない。
     *
     * @param sales 商品ごとの売上。並び順は決まっていない。null や、null の入ったリストは渡せない
     * @param k     取り出す件数（0以上）
     */
    public List<ProductSales> top(List<ProductSales> sales, int k) {
        // TODO: 演習3-2 このメソッドには、まちがいが2つある。見つけて直す。
        //       「1件入れて、k 件を超えたら1件取り出す」という for 文の形は、このままでよい。
        PriorityQueue<ProductSales> queue = newQueue(BEST_FIRST);
        for (ProductSales item : sales) {
            queue.offer(item);
            if (queue.size() > k) {
                queue.poll();
            }
        }
        return new ArrayList<>(queue);
    }
}
