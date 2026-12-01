package com.example.basics.aop;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

/**
 * 「Service のメソッドにかかった時間を表示する」という処理を、Service のコードを変えずに足す（AOP）。
 */
@Aspect
@Component
public class ExecutionTimeLoggingAspect {

    // execution(...)：どのメソッドに処理を足すかの指定（ポイントカット）。
    // 「com.example.basics.task パッケージの、名前が Service で終わるクラスの、すべてのメソッド」
    @Around("execution(* com.example.basics.task.*Service.*(..))")
    public Object logExecutionTime(ProceedingJoinPoint joinPoint) throws Throwable {
        long start = System.nanoTime();
        try {
            // 本来のメソッドを呼び出す
            return joinPoint.proceed();
        } finally {
            long elapsedMicros = (System.nanoTime() - start) / 1_000;
            System.out.println("[AOP] " + joinPoint.getSignature().toShortString()
                    + " にかかった時間: " + elapsedMicros + " マイクロ秒");
        }
    }
}
