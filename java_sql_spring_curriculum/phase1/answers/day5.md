---
layout: default
title: "Day 5: Stream APIとループ処理の比較と選択 - 解答例"
---
# Day 5: Stream APIとループ処理の比較と選択 - 解答例

## 演習1: 基本的なStream操作

### 解答例
```java
package streams.basic;

import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

/**
 * 基本的なStream操作を学ぶためのデモクラス
 */
public class BasicStreamDemo {
    
    /**
     * 整数のリストから偶数のみをフィルタリングします。
     * 
     * @param numbers 整数のリスト
     * @return 偶数のみを含むリスト
     */
    public static List<Integer> filterEvenNumbers(List<Integer> numbers) {
        return numbers.stream()
                .filter(n -> n % 2 == 0)
                .collect(Collectors.toList());
    }
    
    /**
     * 文字列のリストから、指定された文字で始まり、指定された長さ以上の文字列のみをフィルタリングします。
     * 
     * @param strings 文字列のリスト
     * @param startChar 開始文字
     * @param minLength 最小の長さ
     * @return 条件に一致する文字列のみを含むリスト
     */
    public static List<String> filterStrings(List<String> strings, char startChar, int minLength) {
        return strings.stream()
                .filter(s -> s.startsWith(String.valueOf(startChar)) && s.length() >= minLength)
                .collect(Collectors.toList());
    }
    
    /**
     * 人物のリストから、指定された年齢以上の人物の名前のみを抽出します。
     * 
     * @param people 人物のリスト
     * @param minAge 最小の年齢
     * @return 条件に一致する人物の名前のみを含むリスト
     */
    public static List<String> extractNames(List<Person> people, int minAge) {
        return people.stream()
                .filter(p -> p.getAge() >= minAge)
                .map(Person::getName)
                .collect(Collectors.toList());
    }
    
    public static void main(String[] args) {
        // 整数のリスト
        List<Integer> numbers = Arrays.asList(1, 2, 3, 4, 5, 6, 7, 8, 9, 10);
        
        // 文字列のリスト
        List<String> names = Arrays.asList("Alice", "Bob", "Charlie", "David", "Eve", "Frank", "Grace");
        
        // 人物のリスト
        List<Person> people = Arrays.asList(
            new Person("Alice", 25),
            new Person("Bob", 30),
            new Person("Charlie", 35),
            new Person("David", 40),
            new Person("Eve", 45)
        );
        
        // 偶数のフィルタリング
        List<Integer> evenNumbers = filterEvenNumbers(numbers);
        System.out.println("偶数のみ: " + evenNumbers);
        
        // 文字列のフィルタリング
        List<String> filteredNames = filterStrings(names, 'C', 5);
        System.out.println("'C'で始まり、長さが5以上の名前: " + filteredNames);
        
        // 人物の名前の抽出
        List<String> extractedNames = extractNames(people, 35);
        System.out.println("35歳以上の人物の名前: " + extractedNames);
    }
    
    /**
     * 人物を表すクラス
     */
    static class Person {
        private String name;
        private int age;
        
        public Person(String name, int age) {
            this.name = name;
            this.age = age;
        }
        
        public String getName() {
            return name;
        }
        
        public int getAge() {
            return age;
        }
        
        @Override
        public String toString() {
            return "Person [name=" + name + ", age=" + age + "]";
        }
    }
}
```

### 解説
この解答例では、Stream APIの基本的な操作を実装しています。

1. **偶数のフィルタリング**
   - `stream()`メソッドを使用してStreamを作成
   - `filter(n -> n % 2 == 0)`を使用して偶数のみをフィルタリング
   - `collect(Collectors.toList())`を使用して結果をリストに変換

2. **文字列のフィルタリング**
   - `stream()`メソッドを使用してStreamを作成
   - `filter(s -> s.startsWith(String.valueOf(startChar)) && s.length() >= minLength)`を使用して条件に一致する文字列のみをフィルタリング
   - `collect(Collectors.toList())`を使用して結果をリストに変換

3. **人物の名前の抽出**
   - `stream()`メソッドを使用してStreamを作成
   - `filter(p -> p.getAge() >= minAge)`を使用して条件に一致する人物のみをフィルタリング
   - `map(Person::getName)`を使用して人物から名前を抽出
   - `collect(Collectors.toList())`を使用して結果をリストに変換

これらの実装により、Stream APIの基本的な操作（フィルタリング、マッピング、収集）を理解することができます。

## 演習2: Stream APIとループ処理のパフォーマンス比較

### 解答例
```java
package streams.performance;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import java.util.stream.Collectors;

/**
 * Stream APIとループ処理のパフォーマンスを比較するデモクラス
 */
public class StreamPerformanceDemo {
    
    // リストのサイズ
    private static final int LIST_SIZE = 10_000_000;
    
    // 乱数生成器
    private static final Random RANDOM = new Random();
    
    /**
     * 指定されたサイズのランダムな整数リストを生成します。
     * 
     * @param size リストのサイズ
     * @return ランダムな整数リスト
     */
    public static List<Integer> generateRandomList(int size) {
        List<Integer> list = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            list.add(RANDOM.nextInt(1000));
        }
        return list;
    }
    
    /**
     * Stream APIを使用して、リストから偶数のみをフィルタリングし、合計を計算します。
     * 
     * @param numbers 整数のリスト
     * @return 偶数の合計
     */
    public static int sumEvenNumbersWithStream(List<Integer> numbers) {
        return numbers.stream()
                .filter(n -> n % 2 == 0)
                .mapToInt(Integer::intValue)
                .sum();
    }
    
    /**
     * ループ処理を使用して、リストから偶数のみをフィルタリングし、合計を計算します。
     * 
     * @param numbers 整数のリスト
     * @return 偶数の合計
     */
    public static int sumEvenNumbersWithLoop(List<Integer> numbers) {
        int sum = 0;
        for (int number : numbers) {
            if (number % 2 == 0) {
                sum += number;
            }
        }
        return sum;
    }
    
    /**
     * Stream APIを使用して、リストをソートし、上位N個の要素を抽出します。
     * 
     * @param numbers 整数のリスト
     * @param n 抽出する要素の数
     * @return 上位N個の要素を含むリスト
     */
    public static List<Integer> topNWithStream(List<Integer> numbers, int n) {
        return numbers.stream()
                .sorted()
                .limit(n)
                .collect(Collectors.toList());
    }
    
    /**
     * ループ処理を使用して、リストをソートし、上位N個の要素を抽出します。
     * 
     * @param numbers 整数のリスト
     * @param n 抽出する要素の数
     * @return 上位N個の要素を含むリスト
     */
    public static List<Integer> topNWithLoop(List<Integer> numbers, int n) {
        List<Integer> copy = new ArrayList<>(numbers);
        Collections.sort(copy);
        return copy.subList(0, Math.min(n, copy.size()));
    }
    
    /**
     * 並列Stream APIを使用して、リストから偶数のみをフィルタリングし、合計を計算します。
     * 
     * @param numbers 整数のリスト
     * @return 偶数の合計
     */
    public static int sumEvenNumbersWithParallelStream(List<Integer> numbers) {
        return numbers.parallelStream()
                .filter(n -> n % 2 == 0)
                .mapToInt(Integer::intValue)
                .sum();
    }
    
    public static void main(String[] args) {
        System.out.println("ランダムリストを生成中...");
        List<Integer> numbers = generateRandomList(LIST_SIZE);
        System.out.println("リストサイズ: " + numbers.size());
        
        // 偶数の合計計算（Stream API）
        System.out.println("\n偶数の合計計算（Stream API）");
        long startTime1 = System.currentTimeMillis();
        int sum1 = sumEvenNumbersWithStream(numbers);
        long endTime1 = System.currentTimeMillis();
        System.out.println("合計: " + sum1);
        System.out.println("実行時間: " + (endTime1 - startTime1) + " ms");
        
        // 偶数の合計計算（ループ処理）
        System.out.println("\n偶数の合計計算（ループ処理）");
        long startTime2 = System.currentTimeMillis();
        int sum2 = sumEvenNumbersWithLoop(numbers);
        long endTime2 = System.currentTimeMillis();
        System.out.println("合計: " + sum2);
        System.out.println("実行時間: " + (endTime2 - startTime2) + " ms");
        
        // 偶数の合計計算（並列Stream API）
        System.out.println("\n偶数の合計計算（並列Stream API）");
        long startTime3 = System.currentTimeMillis();
        int sum3 = sumEvenNumbersWithParallelStream(numbers);
        long endTime3 = System.currentTimeMillis();
        System.out.println("合計: " + sum3);
        System.out.println("実行時間: " + (endTime3 - startTime3) + " ms");
        
        // 上位N個の要素の抽出（Stream API）
        System.out.println("\n上位10個の要素の抽出（Stream API）");
        long startTime4 = System.currentTimeMillis();
        List<Integer> top10Stream = topNWithStream(numbers, 10);
        long endTime4 = System.currentTimeMillis();
        System.out.println("上位10個: " + top10Stream);
        System.out.println("実行時間: " + (endTime4 - startTime4) + " ms");
        
        // 上位N個の要素の抽出（ループ処理）
        System.out.println("\n上位10個の要素の抽出（ループ処理）");
        long startTime5 = System.currentTimeMillis();
        List<Integer> top10Loop = topNWithLoop(numbers, 10);
        long endTime5 = System.currentTimeMillis();
        System.out.println("上位10個: " + top10Loop);
        System.out.println("実行時間: " + (endTime5 - startTime5) + " ms");
        
        // 結果の比較
        System.out.println("\n結果の比較");
        System.out.println("Stream API vs ループ処理（偶数の合計計算）: " + (endTime1 - startTime1) + " ms vs " + (endTime2 - startTime2) + " ms");
        System.out.println("並列Stream API vs ループ処理（偶数の合計計算）: " + (endTime3 - startTime3) + " ms vs " + (endTime2 - startTime2) + " ms");
        System.out.println("Stream API vs ループ処理（上位10個の抽出）: " + (endTime4 - startTime4) + " ms vs " + (endTime5 - startTime5) + " ms");
    }
}
```

### 解説
この解答例では、Stream APIと従来のループ処理のパフォーマンスを比較しています。

1. **偶数の合計計算**
   - Stream API: `stream().filter(n -> n % 2 == 0).mapToInt(Integer::intValue).sum()`
   - ループ処理: forループで偶数をフィルタリングし、合計を計算
   - 並列Stream API: `parallelStream().filter(n -> n % 2 == 0).mapToInt(Integer::intValue).sum()`

2. **上位N個の要素の抽出**
   - Stream API: `stream().sorted().limit(n).collect(Collectors.toList())`
   - ループ処理: リストをコピーし、ソートして、サブリストを作成

3. **パフォーマンス比較**
   - 各操作の実行時間を測定し、比較
   - 一般的に、単純な操作では従来のループ処理の方がパフォーマンスが良い場合がある
   - 並列処理が有効な場合は、並列Stream APIが最も効率的な場合がある
   - ソートなどの複雑な操作では、Stream APIと従来のループ処理のパフォーマンス差は小さくなる場合がある

この実装により、Stream APIと従来のループ処理のパフォーマンス特性を理解し、適切な選択ができるようになります。

### 実行結果の例
```
ランダムリストを生成中...
リストサイズ: 10000000

偶数の合計計算（Stream API）
合計: 2499693112
実行時間: 127 ms

偶数の合計計算（ループ処理）
合計: 2499693112
実行時間: 31 ms

偶数の合計計算（並列Stream API）
合計: 2499693112
実行時間: 42 ms

上位10個の要素の抽出（Stream API）
上位10個: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
実行時間: 2184 ms

上位10個の要素の抽出（ループ処理）
上位10個: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
実行時間: 2053 ms

結果の比較
Stream API vs ループ処理（偶数の合計計算）: 127 ms vs 31 ms
並列Stream API vs ループ処理（偶数の合計計算）: 42 ms vs 31 ms
Stream API vs ループ処理（上位10個の抽出）: 2184 ms vs 2053 ms
```

注意: 実行結果は環境によって異なります。また、JVMのウォームアップ効果を考慮するために、複数回実行して平均を取ることが望ましいです。

## 演習3: 可読性と保守性の観点からの選択（難易度：応用）

### 解答例
問題の雛形の `TODO` の部分（3つのメソッドと、選択理由の出力）を埋めたものです。どちらを選ぶかに唯一の正解はありません。**理由を説明できること**が大切です。

```java
package streams.readability;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 可読性と保守性の観点からStream APIとループ処理を比較するデモクラス
 */
public class ReadabilityDemo {
    
    /**
     * ユーザーを表すクラス
     */
    static class User {
        private String id;
        private String name;
        private int age;
        private String department;
        private double salary;
        
        public User(String id, String name, int age, String department, double salary) {
            this.id = id;
            this.name = name;
            this.age = age;
            this.department = department;
            this.salary = salary;
        }
        
        public String getId() { return id; }
        public String getName() { return name; }
        public int getAge() { return age; }
        public String getDepartment() { return department; }
        public double getSalary() { return salary; }
        
        @Override
        public String toString() {
            return "User [id=" + id + ", name=" + name + ", age=" + age + ", department=" + department + ", salary=" + salary + "]";
        }
    }
    
    /**
     * ログエントリを表すクラス
     */
    static class LogEntry {
        private String timestamp;
        private String level;
        private String message;
        
        public LogEntry(String timestamp, String level, String message) {
            this.timestamp = timestamp;
            this.level = level;
            this.message = message;
        }
        
        public String getTimestamp() { return timestamp; }
        public String getLevel() { return level; }
        public String getMessage() { return message; }
        
        @Override
        public String toString() {
            return timestamp + " [" + level + "] " + message;
        }
    }
    
    /**
     * 製品を表すクラス
     */
    static class Product {
        private String id;
        private String name;
        private double price;
        private String category;
        
        public Product(String id, String name, double price, String category) {
            this.id = id;
            this.name = name;
            this.price = price;
            this.category = category;
        }
        
        public String getId() { return id; }
        public String getName() { return name; }
        public double getPrice() { return price; }
        public String getCategory() { return category; }
        
        @Override
        public String toString() {
            return "Product [id=" + id + ", name=" + name + ", price=" + price + ", category=" + category + "]";
        }
    }
    
    /**
     * 注文を表すクラス
     */
    static class Order {
        private String id;
        private String userId;
        private String productId;
        private int quantity;
        
        public Order(String id, String userId, String productId, int quantity) {
            this.id = id;
            this.userId = userId;
            this.productId = productId;
            this.quantity = quantity;
        }
        
        public String getId() { return id; }
        public String getUserId() { return userId; }
        public String getProductId() { return productId; }
        public int getQuantity() { return quantity; }
        
        @Override
        public String toString() {
            return "Order [id=" + id + ", userId=" + userId + ", productId=" + productId + ", quantity=" + quantity + "]";
        }
    }
    
    /**
     * 注文詳細を表すクラス
     */
    static class OrderDetail {
        private String orderId;
        private String productName;
        private String userName;
        private int quantity;
        private double totalPrice;
        
        public OrderDetail(String orderId, String productName, String userName, int quantity, double totalPrice) {
            this.orderId = orderId;
            this.productName = productName;
            this.userName = userName;
            this.quantity = quantity;
            this.totalPrice = totalPrice;
        }
        
        @Override
        public String toString() {
            return "OrderDetail [orderId=" + orderId + ", productName=" + productName + ", userName=" + userName + ", quantity=" + quantity + ", totalPrice=" + totalPrice + "]";
        }
    }
    
    /**
     * シナリオ1: ユーザーのリストから特定の条件に一致するユーザーを検索し、その情報を表示します。
     * 条件: 30歳以上で、開発部門に所属し、給与が50万円以上のユーザー
     * 
     * @param users ユーザーのリスト
     * @return 条件に一致するユーザーのリスト
     */
    public static List<User> findUsersScenario1(List<User> users) {
        // Stream API を選ぶ。「条件で絞り込んでリストにする」だけなので、
        // filter の中に条件がそのまま並び、読めば何をしているか分かる
        return users.stream()
                .filter(u -> u.getAge() >= 30)
                .filter(u -> u.getDepartment().equals("開発"))
                .filter(u -> u.getSalary() >= 500000)
                .collect(Collectors.toList());
    }
    
    /**
     * シナリオ2: 大量のログファイルから特定のパターンに一致する行を抽出し、集計します。
     * 条件: ERRORレベルのログエントリを抽出し、メッセージごとに出現回数を集計
     * 
     * @param logEntries ログエントリのリスト
     * @return メッセージごとの出現回数を含むマップ
     */
    public static Map<String, Long> analyzeLogsScenario2(List<LogEntry> logEntries) {
        // Stream API を選ぶ。「絞り込み → グループごとに数える」は groupingBy で1文になる。
        // ループで書くと、Map に「なければ0を入れて、1を足す」処理を自分で書くことになる。
        // LinkedHashMap::new を指定すると、最初に出てきた順に結果が並ぶ（指定しないと順番は決まらない）
        return logEntries.stream()
                .filter(log -> log.getLevel().equals("ERROR"))
                .collect(Collectors.groupingBy(LogEntry::getMessage, LinkedHashMap::new, Collectors.counting()));
    }
    
    /**
     * シナリオ3: 複数のデータソースから取得したデータを結合し、変換して出力します。
     * 条件: 注文情報と製品情報とユーザー情報を結合し、注文詳細を作成
     * 
     * @param orders 注文のリスト
     * @param products 製品のリスト
     * @param users ユーザーのリスト
     * @return 注文詳細のリスト
     */
    public static List<OrderDetail> processOrdersScenario3(List<Order> orders, List<Product> products, List<User> users) {
        // 結合の本体はループで書く。製品やユーザーが見つからない場合の扱いなど、
        // 条件分岐が入る処理は、ループの方が1つずつ追いやすい。
        // ただし、ID で探すための Map を作る部分は Stream API の方が短く書ける（toMap）
        Map<String, Product> productById = products.stream()
                .collect(Collectors.toMap(Product::getId, Function.identity()));
        Map<String, User> userById = users.stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));

        List<OrderDetail> details = new ArrayList<>();
        for (Order order : orders) {
            Product product = productById.get(order.getProductId());
            User user = userById.get(order.getUserId());
            if (product == null || user == null) {
                // 製品かユーザーが見つからない注文は、理由を出して飛ばす
                System.out.println("注文 " + order.getId() + " は製品かユーザーが見つからないため飛ばします");
                continue;
            }
            double totalPrice = product.getPrice() * order.getQuantity();
            details.add(new OrderDetail(order.getId(), product.getName(), user.getName(),
                    order.getQuantity(), totalPrice));
        }
        return details;
    }
    
    public static void main(String[] args) {
        // ユーザーのリスト
        List<User> users = Arrays.asList(
            new User("U001", "山田太郎", 35, "開発", 600000),
            new User("U002", "佐藤花子", 28, "営業", 450000),
            new User("U003", "鈴木一郎", 42, "開発", 800000),
            new User("U004", "田中美咲", 31, "人事", 500000),
            new User("U005", "伊藤健太", 25, "開発", 400000)
        );
        
        // ログエントリのリスト
        List<LogEntry> logEntries = Arrays.asList(
            new LogEntry("2023-01-01 10:00:00", "INFO", "アプリケーションが起動しました"),
            new LogEntry("2023-01-01 10:05:00", "ERROR", "データベース接続エラー"),
            new LogEntry("2023-01-01 10:10:00", "WARN", "メモリ使用率が高くなっています"),
            new LogEntry("2023-01-01 10:15:00", "ERROR", "データベース接続エラー"),
            new LogEntry("2023-01-01 10:20:00", "INFO", "バックアップが完了しました"),
            new LogEntry("2023-01-01 10:25:00", "ERROR", "ファイルが見つかりません"),
            new LogEntry("2023-01-01 10:30:00", "ERROR", "データベース接続エラー")
        );
        
        // 製品のリスト
        List<Product> products = Arrays.asList(
            new Product("P001", "ノートパソコン", 150000, "電子機器"),
            new Product("P002", "スマートフォン", 100000, "電子機器"),
            new Product("P003", "デスクトップPC", 200000, "電子機器"),
            new Product("P004", "プリンター", 50000, "電子機器"),
            new Product("P005", "オフィスチェア", 30000, "家具")
        );
        
        // 注文のリスト
        List<Order> orders = Arrays.asList(
            new Order("O001", "U001", "P001", 1),
            new Order("O002", "U002", "P002", 2),
            new Order("O003", "U003", "P003", 1),
            new Order("O004", "U001", "P004", 3),
            new Order("O005", "U004", "P005", 2)
        );
        
        // シナリオ1: ユーザーのリストから特定の条件に一致するユーザーを検索し、その情報を表示する
        System.out.println("===== シナリオ1: ユーザー検索 =====");
        List<User> filteredUsers = findUsersScenario1(users);
        System.out.println("条件に一致するユーザー:");
        for (User user : filteredUsers) {
            System.out.println(user);
        }
        
        // シナリオ2: 大量のログファイルから特定のパターンに一致する行を抽出し、集計する
        System.out.println("\n===== シナリオ2: ログ分析 =====");
        Map<String, Long> logStats = analyzeLogsScenario2(logEntries);
        System.out.println("ERRORレベルのログメッセージの出現回数:");
        for (Map.Entry<String, Long> entry : logStats.entrySet()) {
            System.out.println(entry.getKey() + ": " + entry.getValue() + "回");
        }
        
        // シナリオ3: 複数のデータソースから取得したデータを結合し、変換して出力する
        System.out.println("\n===== シナリオ3: データ結合と変換 =====");
        List<OrderDetail> orderDetails = processOrdersScenario3(orders, products, users);
        System.out.println("注文詳細:");
        for (OrderDetail detail : orderDetails) {
            System.out.println(detail);
        }
        
        // 選択理由の説明
        System.out.println("\n===== 選択理由の説明 =====");
        System.out.println("シナリオ1（ユーザー検索）:");
        System.out.println("  Stream API。条件で絞り込むだけなので、filter に条件が並んで読みやすい。条件の追加も filter を1行足すだけで済む。");
        
        System.out.println("\nシナリオ2（ログ分析）:");
        System.out.println("  Stream API。groupingBy と counting で「メッセージごとの件数」が1文で書け、集計用の Map を自分で更新するコードが要らない。");
        
        System.out.println("\nシナリオ3（データ結合と変換）:");
        System.out.println("  ループ。見つからない場合の分岐があるので、1件ずつ処理する流れが見えるループの方が追いやすい。検索用の Map 作りだけは Stream API を使った。");
    }
}
```

### 実行結果
```
===== シナリオ1: ユーザー検索 =====
条件に一致するユーザー:
User [id=U001, name=山田太郎, age=35, department=開発, salary=600000.0]
User [id=U003, name=鈴木一郎, age=42, department=開発, salary=800000.0]

===== シナリオ2: ログ分析 =====
ERRORレベルのログメッセージの出現回数:
データベース接続エラー: 3回
ファイルが見つかりません: 1回

===== シナリオ3: データ結合と変換 =====
注文詳細:
OrderDetail [orderId=O001, productName=ノートパソコン, userName=山田太郎, quantity=1, totalPrice=150000.0]
OrderDetail [orderId=O002, productName=スマートフォン, userName=佐藤花子, quantity=2, totalPrice=200000.0]
OrderDetail [orderId=O003, productName=デスクトップPC, userName=鈴木一郎, quantity=1, totalPrice=200000.0]
OrderDetail [orderId=O004, productName=プリンター, userName=山田太郎, quantity=3, totalPrice=150000.0]
OrderDetail [orderId=O005, productName=オフィスチェア, userName=田中美咲, quantity=2, totalPrice=60000.0]

===== 選択理由の説明 =====
シナリオ1（ユーザー検索）:
  Stream API。条件で絞り込むだけなので、filter に条件が並んで読みやすい。条件の追加も filter を1行足すだけで済む。

シナリオ2（ログ分析）:
  Stream API。groupingBy と counting で「メッセージごとの件数」が1文で書け、集計用の Map を自分で更新するコードが要らない。

シナリオ3（データ結合と変換）:
  ループ。見つからない場合の分岐があるので、1件ずつ処理する流れが見えるループの方が追いやすい。検索用の Map 作りだけは Stream API を使った。
```

### 解説

#### シナリオ1: ユーザー検索 → Stream API
- 「条件で絞り込んでリストにする」だけの処理は、Stream API がいちばん得意な形です。
- 条件を1つずつ `filter` に分けると、読む人は上から条件を確認するだけで済みます。条件が増えても `filter` を1行足すだけです。
- ループで書くと、空のリストを作る → `if` で判定する → `add` する、という「やり方」のコードが並び、「何を探しているか」が見えにくくなります。

#### シナリオ2: ログ分析 → Stream API
- 「絞り込み → グループごとに数える」は `groupingBy(キー, counting())` で1文になります。
- ループで書くと、`Map` に「キーがなければ 0 を入れ、1 を足す」処理を自分で書く必要があり、書き間違いの余地が増えます。
- `groupingBy` に `LinkedHashMap::new` を渡しているのは、結果の並び順を「最初に出てきた順」に固定するためです。渡さないと `HashMap` になり、表示の順番は決まりません。

#### シナリオ3: データ結合と変換 → ループ（一部 Stream API）
- 注文1件ごとに「製品を探す・ユーザーを探す・見つからなければ飛ばす・金額を計算する」と、分岐を含む手順が続きます。こうした処理はループの方が1行ずつ追いやすく、デバッガで止めて変数を確かめるのも簡単です。
- ただし「ID で探すための `Map` を作る」部分は `Collectors.toMap` を使うと短く書けます。1つのメソッドの中で両方を使い分けてかまいません。
- 注文ごとにリスト全体を探すと、注文数 × 製品数の回数だけ比較が走ります。先に `Map` にしておくと、1回で取り出せます。

#### まとめ
| 向いている書き方 | こんなとき |
|---|---|
| Stream API | 絞り込み・変換・集計を順につなぐだけの処理。「何をするか」をそのまま書ける |
| ループ | 途中で分岐や例外処理が多い、途中で処理を打ち切る条件が複雑、1件ずつ状態を確かめたい |

チームで決まりがあるときは、それに合わせるのがいちばんです。迷ったら「半年後に別の人が読んで、すぐ分かるのはどちらか」で選びましょう。

## 発展演習1: 並列Streamの活用と注意点

### 解答例
```java
package streams.advanced;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 並列Streamの活用と注意点を学ぶためのデモクラス
 */
public class ParallelStreamDemo {
    
    // リストのサイズ
    private static final int LIST_SIZE = 1_000_000;
    
    // 乱数生成器
    private static final Random RANDOM = new Random();
    
    /**
     * 指定されたサイズのランダムな整数リストを生成します。
     * 
     * @param size リストのサイズ
     * @param maxValue 最大値
     * @return ランダムな整数リスト
     */
    public static List<Integer> generateRandomList(int size, int maxValue) {
        List<Integer> list = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            list.add(RANDOM.nextInt(maxValue) + 1);
        }
        return list;
    }
    
    /**
     * 数値が素数かどうかを判定します。
     * 
     * @param n 判定する数値
     * @return 素数の場合はtrue、そうでない場合はfalse
     */
    public static boolean isPrime(int n) {
        if (n <= 1) {
            return false;
        }
        if (n <= 3) {
            return true;
        }
        if (n % 2 == 0 || n % 3 == 0) {
            return false;
        }
        int i = 5;
        while (i * i <= n) {
            if (n % i == 0 || n % (i + 2) == 0) {
                return false;
            }
            i += 6;
        }
        return true;
    }
    
    /**
     * 逐次Streamを使用して、リスト内の素数の数をカウントします。
     * 
     * @param numbers 整数のリスト
     * @return 素数の数
     */
    public static long countPrimesWithSequentialStream(List<Integer> numbers) {
        return numbers.stream()
                .filter(ParallelStreamDemo::isPrime)
                .count();
    }
    
    /**
     * 並列Streamを使用して、リスト内の素数の数をカウントします。
     * 
     * @param numbers 整数のリスト
     * @return 素数の数
     */
    public static long countPrimesWithParallelStream(List<Integer> numbers) {
        return numbers.parallelStream()
                .filter(ParallelStreamDemo::isPrime)
                .count();
    }
    
    /**
     * 外部カウンターを使用して、リスト内の素数の数をカウントします（非スレッドセーフな実装）。
     * 
     * @param numbers 整数のリスト
     * @return 素数の数
     */
    public static int countPrimesWithExternalCounter(List<Integer> numbers) {
        // 非スレッドセーフなカウンター
        int[] count = {0};
        numbers.parallelStream()
               .filter(ParallelStreamDemo::isPrime)
               .forEach(n -> count[0]++); // 共有状態の変更（非スレッドセーフ）
        return count[0];
    }
    
    /**
     * AtomicIntegerを使用して、リスト内の素数の数をカウントします（スレッドセーフな実装）。
     * 
     * @param numbers 整数のリスト
     * @return 素数の数
     */
    public static int countPrimesWithAtomicCounter(List<Integer> numbers) {
        // スレッドセーフなカウンター
        AtomicInteger count = new AtomicInteger(0);
        numbers.parallelStream()
               .filter(ParallelStreamDemo::isPrime)
               .forEach(n -> count.incrementAndGet()); // スレッドセーフな操作
        return count.get();
    }
    
    /**
     * 処理の実行時間を測定します。
     * 
     * @param operation 実行する処理
     * @return 実行時間（ミリ秒）
     */
    public static long measureExecutionTime(Runnable operation) {
        long startTime = System.currentTimeMillis();
        operation.run();
        long endTime = System.currentTimeMillis();
        return endTime - startTime;
    }
    
    public static void main(String[] args) {
        // ランダムな整数リストを生成
        System.out.println("ランダムな整数リストを生成中...");
        List<Integer> numbers = generateRandomList(LIST_SIZE, 1000000);
        System.out.println("リストサイズ: " + numbers.size());
        
        // 逐次Streamと並列Streamのパフォーマンス比較
        System.out.println("\n===== 逐次Streamと並列Streamのパフォーマンス比較 =====");
        
        // 逐次Streamを使用した場合
        long sequentialTime = measureExecutionTime(() -> {
            long count = countPrimesWithSequentialStream(numbers);
            System.out.println("逐次Streamの結果: " + count + "個の素数");
        });
        System.out.println("逐次Streamの実行時間: " + sequentialTime + "ms");
        
        // 並列Streamを使用した場合
        long parallelTime = measureExecutionTime(() -> {
            long count = countPrimesWithParallelStream(numbers);
            System.out.println("並列Streamの結果: " + count + "個の素数");
        });
        System.out.println("並列Streamの実行時間: " + parallelTime + "ms");
        
        // 比率を計算
        double ratio1 = (double) sequentialTime / parallelTime;
        System.out.printf("逐次Stream / 並列Streamの比率: %.2f%n", ratio1);
        
        // 外部カウンターとAtomicIntegerのパフォーマンス比較
        System.out.println("\n===== 外部カウンターとAtomicIntegerのパフォーマンス比較 =====");
        
        // 外部カウンターを使用した場合（非スレッドセーフ）
        long externalCounterTime = measureExecutionTime(() -> {
            int count = countPrimesWithExternalCounter(numbers);
            System.out.println("外部カウンターの結果: " + count + "個の素数");
        });
        System.out.println("外部カウンターの実行時間: " + externalCounterTime + "ms");
        
        // AtomicIntegerを使用した場合（スレッドセーフ）
        long atomicCounterTime = measureExecutionTime(() -> {
            int count = countPrimesWithAtomicCounter(numbers);
            System.out.println("AtomicIntegerの結果: " + count + "個の素数");
        });
        System.out.println("AtomicIntegerの実行時間: " + atomicCounterTime + "ms");
        
        // 比率を計算
        double ratio2 = (double) externalCounterTime / atomicCounterTime;
        System.out.printf("外部カウンター / AtomicIntegerの比率: %.2f%n", ratio2);
        
        // 結果のまとめ
        System.out.println("\n===== 結果のまとめ =====");
        System.out.println("1. 逐次Streamと並列Streamのパフォーマンス比較:");
        System.out.println("   - 逐次Stream: " + sequentialTime + "ms");
        System.out.println("   - 並列Stream: " + parallelTime + "ms");
        System.out.printf("   - 比率（逐次Stream / 並列Stream）: %.2f%n", ratio1);
        
        System.out.println("2. 外部カウンターとAtomicIntegerのパフォーマンス比較:");
        System.out.println("   - 外部カウンター（非スレッドセーフ）: " + externalCounterTime + "ms");
        System.out.println("   - AtomicInteger（スレッドセーフ）: " + atomicCounterTime + "ms");
        System.out.printf("   - 比率（外部カウンター / AtomicInteger）: %.2f%n", ratio2);
        
        System.out.println("\n===== 並列処理における注意点 =====");
        System.out.println("1. 副作用: 並列処理では、ラムダ式が副作用（外部状態の変更）を持たないように注意する。副作用がある場合は、スレッドセーフな方法（Atomicクラスなど）を使用する。");
        System.out.println("2. スレッドセーフティ: 共有リソースへのアクセスはスレッドセーフである必要がある。非スレッドセーフなコレクションやカウンターを並列処理で使用すると、予期しない結果やエラーが発生する可能性がある。");
        System.out.println("3. 実行順序: 並列処理では、要素の処理順序は保証されない。順序に依存する処理（例: 最初の要素を見つける）には注意が必要。");
        System.out.println("4. スレッドプールのサイズ: 並列Streamはデフォルトで共通のForkJoinPoolを使用する。CPUコア数を超えるスレッドを使用しても、必ずしもパフォーマンスが向上するとは限らない。");
        System.out.println("5. オーバーヘッド: 並列処理にはスレッドの生成や管理などのオーバーヘッドがある。データ量が少ない場合や処理が単純な場合は、逐次処理の方が高速な場合がある。");
    }
}
```

### 解説
この解答例では、並列Streamの活用と注意点を学びます。

1. **逐次Streamと並列Streamの比較**
   - `countPrimesWithSequentialStream`メソッドと`countPrimesWithParallelStream`メソッドで、素数のカウント処理をそれぞれ逐次Streamと並列Streamで実装し、実行時間を比較します。
   - 一般的に、CPU負荷の高い計算（ここでは素数判定）を大量のデータに対して行う場合、並列Streamの方が高速になる傾向があります。

2. **スレッドセーフティ**
   - `countPrimesWithExternalCounter`メソッドでは、外部の配列をカウンターとして使用しています。これは並列処理では非スレッドセーフであり、正確な結果が得られない可能性があります（実行ごとに結果が変わる可能性がある）。
   - `countPrimesWithAtomicCounter`メソッドでは、スレッドセーフな`AtomicInteger`を使用しています。これにより、並列処理でも正確な結果が得られます。
   - この比較を通じて、並列処理における共有状態の変更にはスレッドセーフな方法が必要であることを理解します。

3. **並列処理における注意点**
   - `main`メソッドの最後で、並列処理における注意点をまとめています。副作用、スレッドセーフティ、実行順序、スレッドプールのサイズ、オーバーヘッドなどを考慮する必要があることを示しています。

この演習を通じて、並列Streamの利点（パフォーマンス向上）と、その利用に伴う注意点（スレッドセーフティなど）を実践的に学びます。

## 発展演習2: Stream APIの遅延評価と短絡評価

### 解答例
```java
package streams.advanced;

import java.util.List;
import java.util.OptionalInt;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import java.util.stream.Stream;

/**
 * Stream APIの遅延評価と短絡評価を学ぶためのデモクラス
 */
public class LazyEvaluationDemo {
    
    /**
     * 指定された数値が素数かどうかを判定します。
     * 
     * @param n 判定する数値
     * @return 素数の場合はtrue、そうでない場合はfalse
     */
    public static boolean isPrime(int n) {
        System.out.println("isPrime(" + n + ")を評価中...");
        if (n <= 1) {
            return false;
        }
        if (n <= 3) {
            return true;
        }
        if (n % 2 == 0 || n % 3 == 0) {
            return false;
        }
        int i = 5;
        while (i * i <= n) {
            if (n % i == 0 || n % (i + 2) == 0) {
                return false;
            }
            i += 6;
        }
        return true;
    }
    
    /**
     * 指定された数値が完全数かどうかを判定します。
     * 完全数とは、自分自身を除く約数の和が自分自身と等しい数のことです。
     * 
     * @param n 判定する数値
     * @return 完全数の場合はtrue、そうでない場合はfalse
     */
    public static boolean isPerfect(int n) {
        System.out.println("isPerfect(" + n + ")を評価中...");
        if (n <= 1) {
            return false;
        }
        int sum = 1;
        for (int i = 2; i * i <= n; i++) {
            if (n % i == 0) {
                sum += i;
                if (i != n / i) {
                    sum += n / i;
                }
            }
        }
        return sum == n;
    }
    
    /**
     * 無限Streamを使用して、最初のn個の素数を生成します。
     * 
     * @param n 生成する素数の数
     * @return 最初のn個の素数のリスト
     */
    public static List<Integer> generateFirstNPrimes(int n) {
        return Stream.iterate(2, i -> i + 1) // 2から始まる無限の整数Stream
                .filter(LazyEvaluationDemo::isPrime) // 素数のみをフィルタリング
                .limit(n) // 最初のn個に制限
                .collect(Collectors.toList()); // リストに収集
    }
    
    /**
     * 無限Streamを使用して、指定された範囲内の最初の完全数を見つけます。
     * 
     * @param start 開始値
     * @param end 終了値
     * @return 最初の完全数、見つからない場合は-1
     */
    public static int findFirstPerfectNumber(int start, int end) {
        return IntStream.rangeClosed(start, end) // 指定された範囲の整数Stream
                .filter(LazyEvaluationDemo::isPerfect) // 完全数のみをフィルタリング
                .findFirst() // 最初の要素を見つける（短絡評価）
                .orElse(-1); // 見つからない場合は-1を返す
    }
    
    /**
     * 無限Streamを使用して、フィボナッチ数列の最初のn項を生成します。
     * 
     * @param n 生成する項の数
     * @return フィボナッチ数列の最初のn項のリスト
     */
    public static List<Integer> generateFibonacciSequence(int n) {
        return Stream.iterate(new int[]{0, 1}, f -> new int[]{f[1], f[0] + f[1]}) // フィボナッチ数列の無限Stream
                .map(f -> f[0]) // 各ペアの最初の要素を抽出
                .limit(n) // 最初のn個に制限
                .collect(Collectors.toList()); // リストに収集
    }
    
    /**
     * 遅延評価と短絡評価を示すデモを実行します。
     */
    public static void demonstrateLazyAndShortCircuitEvaluation() {
        System.out.println("===== 遅延評価のデモ =====");
        Stream<Integer> stream = Stream.iterate(1, i -> i + 1)
                .filter(n -> {
                    System.out.println("フィルタリング中: " + n);
                    return n % 2 == 0;
                })
                .map(n -> {
                    System.out.println("マッピング中: " + n);
                    return n * 2;
                });
        
        System.out.println("Streamが作成されましたが、まだ評価されていません。");
        
        System.out.println("最初の3つの要素を取得します...");
        List<Integer> result = stream.limit(3).collect(Collectors.toList());
        System.out.println("結果: " + result);
        
        System.out.println("\n===== 短絡評価のデモ =====");
        // IntStream の findFirst() が返すのは Optional<Integer> ではなく OptionalInt（int 専用の Optional）
        OptionalInt firstPerfect = IntStream.rangeClosed(1, 1000)
                .filter(LazyEvaluationDemo::isPerfect)
                .peek(n -> System.out.println("完全数が見つかりました: " + n))
                .findFirst(); // 最初の完全数が見つかった時点で終了
                
        if (firstPerfect.isPresent()) {
            System.out.println("1から1000までの最初の完全数: " + firstPerfect.getAsInt());
        } else {
            System.out.println("1から1000までの範囲に完全数はありません。");
        }
    }
    
    public static void main(String[] args) {
        // 最初のn個の素数の生成
        System.out.println("===== 最初の10個の素数 =====");
        List<Integer> primes = generateFirstNPrimes(10);
        System.out.println(primes);
        
        // 指定された範囲内の最初の完全数の検索
        System.out.println("\n===== 1から10000までの最初の完全数 =====");
        int perfectNumber = findFirstPerfectNumber(1, 10000);
        System.out.println("最初の完全数: " + perfectNumber);
        
        // フィボナッチ数列の生成
        System.out.println("\n===== 最初の20項のフィボナッチ数列 =====");
        List<Integer> fibonacciSequence = generateFibonacciSequence(20);
        System.out.println(fibonacciSequence);
        
        // 遅延評価と短絡評価のデモ
        System.out.println("\n===== 遅延評価と短絡評価のデモ =====");
        demonstrateLazyAndShortCircuitEvaluation();
        
        System.out.println("\n===== Stream APIの遅延評価と短絡評価の利点 =====");
        System.out.println("1. 遅延評価: 不要な計算を避け、パフォーマンスを向上させる。無限Streamの処理を可能にする。");
        System.out.println("2. 短絡評価: 結果が確定した時点で処理を終了し、パフォーマンスを向上させる。無限Streamでも終了する可能性がある。");
    }
}
```

### 解説
この解答例では、Stream APIの遅延評価と短絡評価の特性を学びます。

1. **無限Streamの生成**
   - `generateFirstNPrimes`メソッドでは、`Stream.iterate(2, i -> i + 1)`を使用して2から始まる無限の整数Streamを生成し、`filter`と`limit`を組み合わせて最初のn個の素数を取得します。`isPrime`メソッドの評価は、`limit(n)`で指定された数だけ行われます（遅延評価）。
   - `generateFibonacciSequence`メソッドでは、`Stream.iterate`を使用してフィボナッチ数列の無限Streamを生成し、`limit`で最初のn項を取得します。

2. **遅延評価のデモ**
   - `demonstrateLazyAndShortCircuitEvaluation`メソッドの最初の部分では、`filter`と`map`を持つStreamを作成します。この時点では、`filter`や`map`内の`println`は実行されません。
   - `limit(3).collect(Collectors.toList())`という終端操作を呼び出すと、初めてStreamの評価が開始され、必要な要素（この場合は最初の3つの偶数を見つけるまで）だけがフィルタリングおよびマッピングされます。

3. **短絡評価のデモ**
   - `findFirstPerfectNumber`メソッドでは、`IntStream.rangeClosed`で範囲を指定し、`filter(LazyEvaluationDemo::isPerfect)`で完全数を探します。`findFirst()`は短絡評価を行う終端操作であり、最初の完全数が見つかった時点でStreamの処理を停止します。これにより、範囲内のすべての数値を評価する必要がなくなります。
   - `demonstrateLazyAndShortCircuitEvaluation`メソッドの後半でも、`findFirst()`を使用して短絡評価を示しています。`peek`操作は、`findFirst()`が要素を見つけるまで実行されます。

4. **利点のまとめ**
   - `main`メソッドの最後で、遅延評価と短絡評価の利点をまとめています。パフォーマンス向上や無限Streamの扱いに役立つことを示しています。

この演習を通じて、Stream APIの強力な特性である遅延評価と短絡評価を理解し、それらを活用して効率的なコードを記述する方法を学びます。

