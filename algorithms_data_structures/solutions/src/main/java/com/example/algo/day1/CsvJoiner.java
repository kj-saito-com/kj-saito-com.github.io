package com.example.algo.day1;

import java.util.List;

/**
 * 演習4（発展）：文字列をカンマでつないで1行にする。
 */
public class CsvJoiner {

    /**
     * values をカンマでつなぐ（遅い版。このメソッドは変更しない）。
     * 例：["a", "b", "c"] → "a,b,c"、[] → ""
     */
    public String joinSlow(List<String> values) {
        String line = "";
        for (int i = 0; i < values.size(); i++) {
            if (i > 0) {
                line += ",";
            }
            line += values.get(i);
        }
        return line;
    }

    /**
     * joinSlow と同じ結果を返す（速い版）。10万個でも1秒以内に終わること。
     * String.join と Collectors.joining は使わずに書く（中で何をしているかを考えるため）。
     */
    public String join(List<String> values) {
        // StringBuilder は中の配列に書き足していくので、毎回全体をコピーしない
        StringBuilder line = new StringBuilder();
        // get(i) ではなく拡張 for 文で回す（LinkedList が渡されても、先頭からたどり直さない）
        boolean first = true;
        for (String value : values) {
            if (!first) {
                line.append(',');
            }
            line.append(value);
            first = false;
        }
        return line.toString();
    }
}
