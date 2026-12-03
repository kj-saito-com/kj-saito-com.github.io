package com.example.algo.day5;

import java.util.Objects;

/**
 * DB のカテゴリ表の1行。演習3で使う（このファイルは変更しない）。
 *
 * @param id       カテゴリ ID（主キーなので重ならない）
 * @param parentId 親のカテゴリの ID。一番上のカテゴリでは null
 * @param name     カテゴリ名（別のカテゴリと同じ名前のこともある）
 */
public record CategoryRow(String id, String parentId, String name) {

    public CategoryRow {
        Objects.requireNonNull(id, "カテゴリ ID に null は渡せません");
        Objects.requireNonNull(name, "カテゴリ名に null は渡せません");
    }
}
