package com.example.objmem.day6;

/**
 * CSV（値をカンマで区切った、表のファイル）の文字を組み立てる部品（このファイルは変更しない）。
 * addRow で1行ずつ足していき、最後に build で受け取る。
 */
public class CsvBuilder {

    private final StringBuilder text = new StringBuilder();   // ここまでに足した行

    /** 値をカンマでつないで、1行を足す。 */
    public void addRow(Object... values) {
        for (int i = 0; i < values.length; i++) {
            if (i > 0) {
                text.append(",");
            }
            text.append(values[i]);
        }
        text.append("\n");
    }

    /** 足したすべての行を、1つの文字列で返す。 */
    public String build() {
        return text.toString();
    }
}
