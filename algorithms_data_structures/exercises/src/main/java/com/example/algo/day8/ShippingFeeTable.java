package com.example.algo.day8;

import java.util.HashMap;
import java.util.Map;

/**
 * 演習3-1：購入金額から送料を決める表。
 * 「0円以上は800円、3,000円以上は500円、5,000円以上は0円」のように、下限の金額ごとに送料が決まっている。
 */
public class ShippingFeeTable {

    // TODO: 演習3-1 今は、amount が下限の金額とちょうど同じときしか、送料が見つからない。
    //       Map の種類と、feeFor での引き方を直す（1段階ずつ for 文で調べずに、TreeMap のメソッドを使う）
    private final Map<Integer, Integer> feeByMinAmount;

    /**
     * @param feeByMinAmount 下限の金額 → 送料。並び順は決まっていない。null や、null の入った Map は渡せない。
     *                       ここで写し取るので、あとで元の Map が変わっても影響を受けない
     */
    public ShippingFeeTable(Map<Integer, Integer> feeByMinAmount) {
        this.feeByMinAmount = new HashMap<>(feeByMinAmount);
    }

    /**
     * 購入金額 amount の送料を返す。下限の金額が amount 以下の段階のうち、下限が一番大きいものの送料になる。
     *
     * @throws IllegalArgumentException 当てはまる段階がないとき（amount が、一番小さい下限より小さい、表が空）。
     *                                  amount をメッセージに入れる
     */
    public int feeFor(int amount) {
        Integer fee = feeByMinAmount.get(amount);
        if (fee == null) {
            throw new IllegalArgumentException("送料が決まっていない金額です：" + amount);
        }
        return fee;
    }
}
