package com.example.objmem.day7;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * ログインしてからログアウトするまで、サーバーが取っておく入れ物（このファイルは変更しない）。
 * Web アプリの HttpSession から、この演習で使う機能だけを取り出したもの。
 */
public class Session {

    private final Map<String, Object> attributes = new ConcurrentHashMap<>();   // 名前 → 取っておくもの

    /** name という名前で取っておく。同じ名前のものがあれば、置き換える。 */
    public void setAttribute(String name, Object value) {
        attributes.put(name, value);
    }

    /** name という名前のものを返す。なければ null を返す。 */
    public Object getAttribute(String name) {
        return attributes.get(name);
    }

    /** name という名前のものを取り除く。 */
    public void removeAttribute(String name) {
        attributes.remove(name);
    }
}
