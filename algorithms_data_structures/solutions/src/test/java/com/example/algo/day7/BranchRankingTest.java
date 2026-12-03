package com.example.algo.day7;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class BranchRankingTest {

    private final BranchRanking ranking = new BranchRanking();

    private List<String> sortedCodes(BranchResult... results) {
        return ranking.sort(List.of(results)).stream().map(BranchResult::branchCode).toList();
    }

    @Test
    @DisplayName("同じ地域の中は、損益の大きい順（赤字は後ろ）")
    void sameRegion() {
        assertEquals(List.of("B-02", "B-03", "B-01"), sortedCodes(
                new BranchResult("R1", "B-01", -2_000_000),
                new BranchResult("R1", "B-02", 5_000_000),
                new BranchResult("R1", "B-03", 1_000_000)));
    }

    @Test
    @DisplayName("地域も損益も同じなら、支店コードの小さい順")
    void sameProfit() {
        assertEquals(List.of("B-01", "B-02", "B-03"), sortedCodes(
                new BranchResult("R1", "B-03", 1_000_000),
                new BranchResult("R1", "B-01", 1_000_000),
                new BranchResult("R1", "B-02", 1_000_000)));
    }

    @Test
    @DisplayName("地域が違えば、地域コードの小さい順")
    void regionOrder() {
        assertEquals(List.of("B-04", "B-01", "B-03", "B-02"), sortedCodes(
                new BranchResult("R2", "B-03", 9_000_000),
                new BranchResult("R1", "B-01", 1_000_000),
                new BranchResult("R2", "B-02", 4_000_000),
                new BranchResult("R1", "B-04", 3_000_000)));
    }

    @Test
    @DisplayName("15億円の黒字と10億円の赤字でも、損益の大きい順")
    void largeProfit() {
        BranchResult black = new BranchResult("R1", "B-01", 1_500_000_000);
        BranchResult red = new BranchResult("R1", "B-02", -1_000_000_000);
        // 渡す順番を入れ替えても、同じ結果になる
        assertEquals(List.of("B-01", "B-02"), sortedCodes(black, red));
        assertEquals(List.of("B-01", "B-02"), sortedCodes(red, black));
    }

    @Test
    @DisplayName("渡したリストは、書き換えられない")
    void keepsOriginal() {
        List<BranchResult> results = new ArrayList<>(List.of(
                new BranchResult("R1", "B-01", 1_000_000),
                new BranchResult("R1", "B-02", 5_000_000)));
        List<BranchResult> before = List.copyOf(results);
        ranking.sort(results);
        assertEquals(before, results);
    }
}
