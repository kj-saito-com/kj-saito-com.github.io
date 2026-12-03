package com.example.algo.day7;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * 演習4：マージソート。
 */
public class MergeSorter {

    /**
     * comparator の順に並べた、新しいリストを返す（このメソッドは変更しない）。
     * 渡されたリストは書き換えない。同じ順位の注文は、元の順番のままにする（安定ソート）。
     * リストは ArrayList のように、get(i) が O(1) のものを渡す。リスト・その中の注文・comparator に null は渡せない。
     */
    public List<DeliveryOrder> sort(List<DeliveryOrder> orders, Comparator<DeliveryOrder> comparator) {
        if (orders.size() <= 1) {
            return new ArrayList<>(orders);    // 0件か1件なら、もう並んでいる
        }
        int mid = orders.size() / 2;
        List<DeliveryOrder> left = sort(orders.subList(0, mid), comparator);
        List<DeliveryOrder> right = sort(orders.subList(mid, orders.size()), comparator);
        return merge(left, right, comparator);
    }

    /**
     * それぞれ comparator の順に並んだ left と right を合わせて、全体が並んだ新しいリストを返す。
     * left と right は書き換えない。同じ順位のときは、left の注文を先にする。
     * left と right には、get(i) が O(1) のリストを渡す。null は渡せない。
     */
    List<DeliveryOrder> merge(List<DeliveryOrder> left, List<DeliveryOrder> right, Comparator<DeliveryOrder> comparator) {
        List<DeliveryOrder> merged = new ArrayList<>(left.size() + right.size());
        // TODO: 演習4 今は、left の後ろに right をつなげているだけ。
        //       先頭どうしを比べて、先に来るほうから順に merged へ入れるように書き換える。
        merged.addAll(left);
        merged.addAll(right);
        return merged;
    }
}
