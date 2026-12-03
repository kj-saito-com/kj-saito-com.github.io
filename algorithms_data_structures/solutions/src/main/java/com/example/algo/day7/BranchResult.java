package com.example.algo.day7;

import java.util.Objects;

/**
 * 支店1つの、1年間の損益。演習3で使う（このファイルは変更しない）。
 *
 * @param region     地域コード
 * @param branchCode 支店コード（重ならない）
 * @param profit     損益（円）。赤字なら負の数
 */
public record BranchResult(String region, String branchCode, int profit) {

    public BranchResult {
        Objects.requireNonNull(region, "地域コードに null は渡せません");
        Objects.requireNonNull(branchCode, "支店コードに null は渡せません");
    }
}
