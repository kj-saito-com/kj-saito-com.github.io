package com.example.objmem.day6;

import java.util.ArrayList;
import java.util.List;

/**
 * 社内の文書を保管する「文書サービス」の代わり（このファイルは変更しない）。
 * 文書は、1 から順に付けた番号で区別する。
 * 同時に呼ばれても壊れないように、どのメソッドにも synchronized を付けてある（4節「仕組み」を参照）。
 */
public class DocumentStore {

    private final List<List<String>> documents = new ArrayList<>();   // 文書は、行のリスト

    /** 新しい文書を作り、文書の番号を返す。1行目は題名になる。 */
    public synchronized int create(String title) {
        List<String> document = new ArrayList<>();
        document.add(title);
        documents.add(document);
        return documents.size();
    }

    /** 番号で選んだ文書の最後に、1行を書き足す。 */
    public synchronized void append(int documentId, String line) {
        documents.get(documentId - 1).add(line);
    }

    /** 番号で選んだ文書の、すべての行を返す。 */
    public synchronized List<String> read(int documentId) {
        return List.copyOf(documents.get(documentId - 1));
    }

    /** 文書の数を返す。 */
    public synchronized int size() {
        return documents.size();
    }
}
