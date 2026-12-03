package com.example.algo.day10;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 演習2：注文の夜間処理。結果は正しいが、件数が増えるととても遅い。
 *
 * <p>どのメソッドも、渡されたリストを書き換えない。リストと、その中の注文に null は渡せない。
 * run と removeDuplicates に渡すリストには、同じ注文番号の注文が2回以上入っていることがある。
 * ほかのメソッドに渡すリストでは、注文番号は重ならない。リストは、ArrayList のように get(i) が O(1) のもの。
 */
public class NightlyJob {

    /** 1便に載せる注文の数 */
    private static final int SHIPMENT_SIZE = 10;

    /** 金額の大きい注文として載せる数 */
    private static final int TOP_SIZE = 10;

    /** 金額の大きい順。同じ金額なら、注文番号の小さい順（変更しない） */
    private static final Comparator<SalesOrder> BIGGEST_FIRST =
            Comparator.comparingInt(SalesOrder::amount).reversed()
                    .thenComparing(SalesOrder::orderNo);

    /** 夜間処理の全体（変更しない）。received は、受け付けた順に並んでいて、同じ注文が2回届いていることがある */
    public NightlyResult run(List<SalesOrder> received) {
        List<SalesOrder> orders = removeDuplicates(received);
        return new NightlyResult(totalByMember(orders), shippingFee(orders), shipments(orders),
                topOrders(orders, TOP_SIZE), toCsv(orders));
    }

    /** 同じ注文番号の注文が2回以上あれば、最初の1件だけを残し、元の順番のまま、新しいリスト（get(i) が O(1) のもの）で返す */
    public List<SalesOrder> removeDuplicates(List<SalesOrder> orders) {
        List<SalesOrder> result = new ArrayList<>();
        Set<String> seen = new HashSet<>();    // もう見た注文番号
        for (SalesOrder order : orders) {
            if (seen.add(order.orderNo())) {    // もう入っていれば false
                result.add(order);
            }
        }
        return result;
    }

    /** 会員ごとに金額を合計し、会員が初めて出てきた順に並べて返す */
    public List<MemberTotal> totalByMember(List<SalesOrder> orders) {
        Map<String, Long> totals = new LinkedHashMap<>();    // 初めて出てきた順に並ぶ
        for (SalesOrder order : orders) {
            totals.merge(order.memberId(), (long) order.amount(), Long::sum);
        }
        List<MemberTotal> result = new ArrayList<>(totals.size());
        for (Map.Entry<String, Long> entry : totals.entrySet()) {
            result.add(new MemberTotal(entry.getKey(), entry.getValue()));
        }
        return result;
    }

    /** 送料の合計を返す。1件の送料は、5,000円以上なら 0円、3,000円以上なら 500円、それより小さければ 800円 */
    public long shippingFee(List<SalesOrder> orders) {
        int[] minAmounts = {5_000, 3_000, 0};    // 下限の金額（大きい順）
        int[] fees = {0, 500, 800};
        long total = 0;
        for (SalesOrder order : orders) {
            for (int i = 0; i < minAmounts.length; i++) {
                if (order.amount() >= minAmounts[i]) {
                    total += fees[i];
                    break;
                }
            }
        }
        return total;
    }

    /**
     * 注文を、前から順に 10 件ずつ便に分け、便ごとの注文番号のリストを返す。最後の便は、10 件より少ないことがある。
     *
     * <p>remove(0) があるので O(n²) だが、想定最大の20万件で全体が目標（10秒）に収まるので、直さずに残している。
     * 想定の件数が20万件より増えるときは、その件数で測り直す。
     */
    public List<List<String>> shipments(List<SalesOrder> orders) {
        List<SalesOrder> waiting = new ArrayList<>(orders);    // 発送を待っている注文
        List<List<String>> result = new ArrayList<>();
        while (!waiting.isEmpty()) {
            List<String> shipment = new ArrayList<>();
            while (shipment.size() < SHIPMENT_SIZE && !waiting.isEmpty()) {
                shipment.add(waiting.remove(0).orderNo());
            }
            result.add(shipment);
        }
        return result;
    }

    /** 金額の大きい順に、k 件（足りなければ全部）を新しいリストで返す。同じ金額なら、注文番号の小さい順。k は0以上 */
    public List<SalesOrder> topOrders(List<SalesOrder> orders, int k) {
        List<SalesOrder> ranking = new ArrayList<>(orders);
        ranking.sort(BIGGEST_FIRST);    // 全部そろってから、1回だけ並べる
        return new ArrayList<>(ranking.subList(0, Math.min(k, ranking.size())));
    }

    /** 「注文番号,会員 ID,金額」の行を、元の順番のままつないで返す。どの行も、最後は改行（{@code \n}）。0件なら空の文字列 */
    public String toCsv(List<SalesOrder> orders) {
        StringBuilder csv = new StringBuilder();
        for (SalesOrder order : orders) {
            csv.append(order.orderNo()).append(',').append(order.memberId()).append(',').append(order.amount()).append('\n');
        }
        return csv.toString();
    }
}
