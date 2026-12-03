package com.example.algo.day5;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 演習3：「家電 > パソコン > ノート」のような、一番上のカテゴリからの道のり（パンくず）を作る。
 */
public class Breadcrumb {

    /**
     * 一番上のカテゴリから id のカテゴリまでの名前を、" > " でつないで返す。
     * 親をたどる段数は、循環している場合も含めて、同じカテゴリに戻るまで100段以内とする（再帰で積みきれる深さ）。
     *
     * @param id       道のりを作るカテゴリの ID（null は渡せない）
     * @param rowsById カテゴリ ID から行を引く Map（読むだけで、書き換えない）
     * @throws IllegalStateException id や、その親をたどった先のカテゴリが rowsById にないとき。
     *                               親をたどると同じカテゴリに戻ってくる（親子が循環している）とき。
     *                               どちらも、そのカテゴリの ID をメッセージに入れる
     */
    public String path(String id, Map<String, CategoryRow> rowsById) {
        List<String> names = new ArrayList<>();
        addNames(id, rowsById, names, new HashSet<>());
        return String.join(" > ", names);
    }

    /** 一番上のカテゴリから id のカテゴリまでの名前を、names の最後に順に足す。visitedIds は、もう通ったカテゴリの ID */
    private void addNames(String id, Map<String, CategoryRow> rowsById, List<String> names, Set<String> visitedIds) {
        // add は、もう入っていれば false を返す。同じカテゴリに戻ってきたら、親子が循環している
        if (!visitedIds.add(id)) {
            throw new IllegalStateException("カテゴリの親子が循環しています：" + id);
        }
        CategoryRow row = rowsById.get(id);
        if (row == null) {
            throw new IllegalStateException("カテゴリがありません：" + id);
        }
        if (row.parentId() != null) {
            // 先に、一番上から親までの名前を足す
            addNames(row.parentId(), rowsById, names, visitedIds);
        }
        // そのあとで、自分の名前を足す
        names.add(row.name());
    }
}
