package com.example.objmem.day5;

import java.util.ArrayList;
import java.util.List;

/**
 * 見つけたエラーを集める入れ物（このファイルは変更しない）。
 */
public class ErrorList {

    private final List<String> messages = new ArrayList<>();

    /** エラーを1件足す。 */
    public void add(int lineNumber, String message) {
        messages.add(lineNumber + "行目：" + message);
    }

    /** 足した順に並んだエラーの一覧を、変更できないリストで返す。 */
    public List<String> getMessages() {
        return List.copyOf(messages);
    }
}
