package com.example.objmem.day5;

/**
 * 1日の注文受付処理。Web と電話の窓口を持つ。
 *
 * <p>条件：
 * <ul>
 *   <li>1日の受付処理の中では、どの窓口で受け付けても、注文番号は重複しない。受け付けた順に 1 から続く番号になる</li>
 *   <li>別の日の受付処理の番号には影響しない。どの日も 001 から始まる</li>
 *   <li>同じ受付日の DailyReception は、1つだけ作るものとする</li>
 *   <li>注文は、1件ずつ順に受け付けるものとする（同時には呼ばない）</li>
 * </ul>
 */
public class DailyReception {

    private final WebDesk webDesk;
    private final PhoneDesk phoneDesk;

    /**
     * @param receptionDate 受付日（4月10日なら 0410）
     */
    public DailyReception(String receptionDate) {
        // 採番器は、1日の受付処理に1つ。作るのはここだけで、窓口には渡す
        OrderNumberGenerator generator = new OrderNumberGenerator(receptionDate);
        this.webDesk = new WebDesk(generator);
        this.phoneDesk = new PhoneDesk(generator);
    }

    /** Web の注文を1件受け付ける。 */
    public Order acceptFromWeb(String productName) {
        return webDesk.accept(productName);
    }

    /** 電話の注文を1件受け付ける。 */
    public Order acceptFromPhone(String productName) {
        return phoneDesk.accept(productName);
    }
}
