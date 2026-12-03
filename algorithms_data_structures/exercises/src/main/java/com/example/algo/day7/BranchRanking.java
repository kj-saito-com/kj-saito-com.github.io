package com.example.algo.day7;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * 演習3：支店の損益の一覧を、報告書に載せる順に並べる。
 */
public class BranchRanking {

    // TODO: 演習3 この Comparator には、まちがいが2つある。見つけて直す。
    /** 地域コードの小さい順。同じ地域の中は、損益の大きい順。損益も同じなら、支店コードの小さい順 */
    private static final Comparator<BranchResult> REPORT_ORDER =
            Comparator.comparing(BranchResult::region)
                    .thenComparing((a, b) -> a.profit() - b.profit())
                    .reversed()
                    .thenComparing(BranchResult::branchCode);

    /**
     * 報告書に載せる順に並べた、新しいリストを返す（このメソッドは変更しない）。
     * 渡されたリストは書き換えない。リストと、その中の支店に null は渡せない。
     */
    public List<BranchResult> sort(List<BranchResult> results) {
        List<BranchResult> sorted = new ArrayList<>(results);
        sorted.sort(REPORT_ORDER);
        return sorted;
    }
}
