package com.example.algo.day3;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * 演習3：括弧の対応を調べる。
 */
public class BracketChecker {

    /**
     * text の中の括弧 ( ) [ ] { } が、正しく対応しているかを返す。括弧以外の文字は無視する。
     * 例：「(a[b]c)」→ true、「([)]」→ false、「(()」→ false、「)(」→ false、「」→ true
     */
    public boolean isBalanced(String text) {
        Deque<Character> stack = new ArrayDeque<>();
        // TODO: 演習3 ここを書く。
        //       1. text を1文字ずつ見る
        //       2. 開き括弧 ( [ { なら、stack に push する
        //       3. 閉じ括弧 ) ] } なら、stack が空なら false。空でなければ pop して、対になる開き括弧か確かめる（違えば false）
        //       4. 最後まで見たら、stack が空なら true（開き括弧が残っていれば false）
        return false;
    }
}
