package com.example.algo.day7;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * 挿入ソート。演習4で、マージソートと時間を比べるために使う（このファイルは変更しない）。
 */
public class InsertionSorter {

    /**
     * comparator の順に並べた、新しいリストを返す。渡されたリストは書き換えない。
     * リスト・その中の注文・comparator に null は渡せない。
     */
    public List<DeliveryOrder> sort(List<DeliveryOrder> orders, Comparator<DeliveryOrder> comparator) {
        List<DeliveryOrder> sorted = new ArrayList<>(orders);
        for (int i = 1; i < sorted.size(); i++) {
            DeliveryOrder current = sorted.get(i);
            int j = i;
            while (j > 0 && comparator.compare(sorted.get(j - 1), current) > 0) {
                sorted.set(j, sorted.get(j - 1));
                j--;
            }
            sorted.set(j, current);
        }
        return sorted;
    }
}
