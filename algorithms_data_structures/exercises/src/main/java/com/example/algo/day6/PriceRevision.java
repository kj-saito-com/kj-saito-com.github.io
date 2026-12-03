package com.example.algo.day6;

import java.time.LocalDate;
import java.util.Objects;

/**
 * 単価の改定1回分。演習3で使う（このファイルは変更しない）。
 *
 * @param startDate 適用開始日（この日から、新しい単価になる）
 * @param price     単価（円）
 */
public record PriceRevision(LocalDate startDate, int price) {

    public PriceRevision {
        Objects.requireNonNull(startDate, "適用開始日に null は渡せません");
    }
}
