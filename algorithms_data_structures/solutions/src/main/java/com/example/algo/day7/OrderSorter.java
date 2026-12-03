package com.example.algo.day7;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * 演習2：発送する注文を、画面で選んだ順に並べる。
 * どのメソッドも、並べた新しいリストを返し、渡されたリストは書き換えない。
 * リストと、その中の注文に null は渡せない。注文番号は重ならない。
 */
public class OrderSorter {

    /** 金額の大きい順に並べる。金額が同じなら、注文番号の小さい順（String の compareTo の順）にする */
    public List<DeliveryOrder> sortByAmountDesc(List<DeliveryOrder> orders) {
        List<DeliveryOrder> sorted = new ArrayList<>(orders);
        sorted.sort(Comparator.comparingInt(DeliveryOrder::amount).reversed()
                .thenComparing(DeliveryOrder::orderNo));
        return sorted;
    }

    /**
     * 発送予定日の早い順に並べる。発送予定日が決まっていない（null の）注文は、最後にまとめる。
     * 発送予定日が同じとき、どちらも決まっていないときは、注文番号の小さい順（String の compareTo の順）にする。
     */
    public List<DeliveryOrder> sortByShipDate(List<DeliveryOrder> orders) {
        List<DeliveryOrder> sorted = new ArrayList<>(orders);
        sorted.sort(Comparator.comparing(DeliveryOrder::shipDate, Comparator.nullsLast(Comparator.naturalOrder()))
                .thenComparing(DeliveryOrder::orderNo));
        return sorted;
    }
}
