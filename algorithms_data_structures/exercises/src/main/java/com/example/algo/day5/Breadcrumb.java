package com.example.algo.day5;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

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
        addNames(id, rowsById, names);
        return String.join(" > ", names);
    }

    // TODO: 演習3 親子が循環しているときに、IllegalStateException を投げるように直す。
    //       今は、循環していると終わらず、StackOverflowError になる。
    //       通ったカテゴリの ID を覚えておく Set を引数に足し、もう一度同じ ID に来たら、その ID をメッセージに入れた例外を投げる。
    /** 一番上のカテゴリから id のカテゴリまでの名前を、names の最後に順に足す */
    private void addNames(String id, Map<String, CategoryRow> rowsById, List<String> names) {
        CategoryRow row = rowsById.get(id);
        if (row == null) {
            throw new IllegalStateException("カテゴリがありません：" + id);
        }
        if (row.parentId() != null) {
            // 先に、一番上から親までの名前を足す
            addNames(row.parentId(), rowsById, names);
        }
        // そのあとで、自分の名前を足す
        names.add(row.name());
    }
}
