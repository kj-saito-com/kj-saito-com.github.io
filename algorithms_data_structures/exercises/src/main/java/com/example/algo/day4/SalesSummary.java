package com.example.algo.day4;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 演習3-2：売上を「店舗と商品の組」ごとに合計する。
 */
public class SalesSummary {

    /**
     * 売上を、店舗と商品の組ごとに合計して返す。
     * 返す Map を順に見ると、sales に最初に出てきた組から順に並んでいる。sales は変更しない。
     *
     * @param sales 売上の一覧（DB から ORDER BY で販売日時の順に取ったもの）
     */
    public Map<SalesKey, Integer> totalByKey(List<Sale> sales) {
        // TODO: 演習3-2 最初に出てきた順に並ぶように、この1行を直す（import も変える）。
        Map<SalesKey, Integer> totals = new HashMap<>();
        for (Sale sale : sales) {
            // merge：キーがなければ金額をそのまま入れ、あれば今の値に足す
            totals.merge(new SalesKey(sale.storeId(), sale.productCode()), sale.amount(), Integer::sum);
        }
        return totals;
    }
}
