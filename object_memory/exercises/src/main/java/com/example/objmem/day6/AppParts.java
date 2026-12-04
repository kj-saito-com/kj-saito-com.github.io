package com.example.objmem.day6;

/**
 * アプリで使う部品を、まとめたもの（このファイルは変更しない）。
 */
public class AppParts {

    public static final SalesTable SALES = new SalesTable();
    public static final DocumentStore STORE = new DocumentStore();
    public static final DocumentWriter WRITER = new DocumentWriter(STORE);
}
