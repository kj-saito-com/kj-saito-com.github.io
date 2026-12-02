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
        for (char c : text.toCharArray()) {
            if (c == '(' || c == '[' || c == '{') {
                // 開き括弧は、あとで対になる閉じ括弧が来るまで積んでおく
                stack.push(c);
            } else if (c == ')' || c == ']' || c == '}') {
                // 閉じ括弧の相手は、「一番最後に積んだ開き括弧」でなければならない
                if (stack.isEmpty()) {
                    return false;
                }
                char open = stack.pop();
                if (!matches(open, c)) {
                    return false;
                }
            }
        }
        // 開き括弧が残っていれば、閉じられていない
        return stack.isEmpty();
    }

    private boolean matches(char open, char close) {
        return (open == '(' && close == ')')
                || (open == '[' && close == ']')
                || (open == '{' && close == '}');
    }
}
