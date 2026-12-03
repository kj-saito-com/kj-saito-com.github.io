package com.example.algo.day6;

import java.time.LocalDate;
import java.util.List;

/**
 * 演習3：単価の改定の履歴から、ある日の単価を調べる。
 */
public class PriceHistory {

    /**
     * date の日に適用されている単価を返す（このメソッドは変更しない）。
     * 適用開始日が date 以前の改定のうち、最後のものの単価になる。
     *
     * @param revisions 単価の改定の履歴。適用開始日の早い順に並んでいて、適用開始日は重ならない。
     *                  ArrayList のように、get(i) が O(1) のリストを渡す。読むだけで、書き換えない。null は渡せない
     * @param date      単価を調べる日（null は渡せない）
     * @throws IllegalArgumentException date が、最初の適用開始日より前のとき。履歴が空のとき。
     *                                  どちらも、date をメッセージに入れる
     */
    public int priceAt(List<PriceRevision> revisions, LocalDate date) {
        int next = firstStartingAfter(revisions, date);
        if (next == 0) {
            throw new IllegalArgumentException("単価が決まっていない日です：" + date);
        }
        // 「date より後に始まる最初の改定」の1つ前が、date の日に適用されている改定
        return revisions.get(next - 1).price();
    }

    // TODO: 演習3 このメソッドには、まちがいが2つある。見つけて直す。
    //       範囲の表し方（left 以上 right 未満）と、最後の return left; は、このままでよい。
    /** 適用開始日が date より後になる、最初の添字を返す。そのような改定がなければ revisions.size() を返す */
    private int firstStartingAfter(List<PriceRevision> revisions, LocalDate date) {
        int left = 0;
        int right = revisions.size();
        while (left < right) {
            int mid = left + (right - left) / 2;
            if (revisions.get(mid).startDate().isBefore(date)) {
                left = mid;
            } else {
                right = mid;
            }
        }
        return left;
    }
}
