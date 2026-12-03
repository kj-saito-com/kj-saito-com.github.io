package com.example.objmem.day5;

import java.util.List;

/**
 * 注文ファイルの、1回の取り込み。
 *
 * <p>条件：
 * <ul>
 *   <li>どのチェックで見つけたエラーも、getErrors に、見つけた順に入っている</li>
 *   <li>別の取り込みのエラーは混ざらない</li>
 *   <li>取り込みのたびに、新しい OrderImport を作る。1つの OrderImport で run を呼ぶのは1回だけとする</li>
 *   <li>行は、1行ずつ順に調べる</li>
 * </ul>
 */
public class OrderImport {

    // TODO: 演習1 上の条件を満たすように直す
    private final ErrorList errors = new ErrorList();
    private final ProductChecker productChecker = new ProductChecker();
    private final QuantityChecker quantityChecker = new QuantityChecker();

    /** すべての行を、上から順に調べる。 */
    public void run(List<OrderRow> rows) {
        for (OrderRow row : rows) {
            productChecker.check(row);
            quantityChecker.check(row);
        }
    }

    /** この取り込みで見つけたエラーを返す。 */
    public List<String> getErrors() {
        return errors.getMessages();
    }
}
