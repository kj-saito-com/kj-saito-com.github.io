package com.example.objmem.day2;

/**
 * 注文番号。
 */
// TODO: 演習1 このクラスを record に書き換える（value() と toString() の結果は、今と同じになる）
public class OrderId {

    private final String value;

    /**
     * @param value 注文番号の文字列（A001 など。null は渡さない）
     */
    public OrderId(String value) {
        this.value = value;
    }

    public String value() {
        return value;
    }

    @Override
    public String toString() {
        return "OrderId[value=" + value + "]";
    }
}
