package com.example.objmem.day6;

/**
 * アプリで使う部品（このファイルは変更しない）。どれも、アプリが始まるときに1つだけ作り、みんなで使う。
 */
public class AppParts {

    public static final SalesTable SALES = new SalesTable();
    public static final DocumentStore STORE = new DocumentStore();
    public static final DocumentWriter WRITER = new DocumentWriter(STORE);
}
