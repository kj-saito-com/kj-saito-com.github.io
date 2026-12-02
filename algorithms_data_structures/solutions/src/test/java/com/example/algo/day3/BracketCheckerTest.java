package com.example.algo.day3;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class BracketCheckerTest {

    private final BracketChecker checker = new BracketChecker();

    @Test
    @DisplayName("正しく対応している括弧は true")
    void balanced() {
        assertTrue(checker.isBalanced("()"));
        assertTrue(checker.isBalanced("([]{})"));
        assertTrue(checker.isBalanced("{[()()]}"));
        assertTrue(checker.isBalanced("list.get(map.get(key[0]))"));
    }

    @Test
    @DisplayName("括弧がなければ true（空の文字列も）")
    void noBrackets() {
        assertTrue(checker.isBalanced(""));
        assertTrue(checker.isBalanced("abc"));
    }

    @Test
    @DisplayName("閉じ方の順番がまちがっていれば false")
    void wrongOrder() {
        assertFalse(checker.isBalanced("([)]"));
        assertFalse(checker.isBalanced("{(})"));
    }

    @Test
    @DisplayName("開き括弧が閉じられていなければ false")
    void notClosed() {
        assertFalse(checker.isBalanced("(()"));
        assertFalse(checker.isBalanced("["));
    }

    @Test
    @DisplayName("対になる開き括弧がない閉じ括弧があれば false")
    void unexpectedClose() {
        assertFalse(checker.isBalanced(")("));
        assertFalse(checker.isBalanced("())"));
    }
}
