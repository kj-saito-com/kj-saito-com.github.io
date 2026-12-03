package com.example.objmem.day8;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 商品を検索するサービス。アプリに1つだけ作り、みんなで使う。
 *
 * <p>条件：
 * <ul>
 *   <li>同じ言葉の検索は、キャッシュにあれば、データベースを読まずに返す</li>
 *   <li>キャッシュに取っておくのは、MAX_SIZE 種類までにする</li>
 *   <li>上限を超えたら、最後に検索されてから、いちばん時間がたったものを1つ取り除く</li>
 *   <li>商品は、アプリが動いている間は変わらないものとする</li>
 * </ul>
 */
public class ProductSearch {

    /** 取っておく検索結果の上限（種類）。 */
    static final int MAX_SIZE = 100;

    // 検索した言葉 → 検索結果。使った順に並び、上限を超えたら先頭（いちばん長く使われていないもの）を取り除く
    private final Map<String, List<Product>> cache = Collections.synchronizedMap(
            new LinkedHashMap<>(16, 0.75f, true) {
                @Override
                protected boolean removeEldestEntry(Map.Entry<String, List<Product>> eldest) {
                    return size() > MAX_SIZE;
                }
            });

    private final ProductDao dao;

    public ProductSearch(ProductDao dao) {
        this.dao = dao;
    }

    /** keyword に当てはまる商品を返す。 */
    public List<Product> find(String keyword) {
        List<Product> products = cache.get(keyword);
        if (products == null) {
            products = dao.findByKeyword(keyword);
            cache.put(keyword, products);
        }
        return products;
    }

    /** キャッシュに取っておいている検索結果が、何種類あるかを返す。 */
    public int cacheSize() {
        return cache.size();
    }
}
