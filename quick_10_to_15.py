"""
🎯 QUICK START - تحويل $10 إلى $15 الآن
السريع والحقيقي والآمن
"""

import ccxt
import time
from datetime import datetime

class Quick10To15Bot:
    """
    تحويل سريع من $10 إلى $15
    هدف: 50% في أسرع وقت ممكن
    """
    
    def __init__(self):
        self.exchange = ccxt.binance({
            'enableRateLimit': True,
            'timeout': 30000,
        })
        self.initial = 10.0
        self.target = 15.0
        self.current = 10.0
        
    def strategy_quick_win(self):
        """
        استراتيجية سريعة للفوز
        تبحث عن:
        1. العملات التي ترتفع بسرعة
        2. نقاط الدخول الذكية
        3. خروج سريع برابح 50%+
        """
        
        print(f"\n{'='*80}")
        print(f"🚀 استراتيجية التحويل السريع: $10 → $15")
        print(f"{'='*80}\n")
        
        # قائمة العملات التي تتحرك بسرعة
        volatile_coins = [
            'DOGE/USDT',
            'SHIB/USDT', 
            'PEPE/USDT',
            'FLOKI/USDT',
            'XRP/USDT',
            'ADA/USDT',
            'SOL/USDT',
            'BNB/USDT',
        ]
        
        print("📊 مسح العملات السريعة...\n")
        print(f"{'العملة':15} | {'السعر الحالي':15} | {'التغيير 24ح':15} | {'الفرصة':15}")
        print("─" * 65)
        
        opportunities = []
        
        for symbol in volatile_coins:
            try:
                ticker = self.exchange.fetch_ticker(symbol)
                change = ticker.get('percentage', 0)
                price = ticker['last']
                
                # البحث عن العملات التي تنخفض قليلاً (نقطة شراء جيدة)
                if -5 < change < -0.5:
                    opportunity_score = abs(change) * 2  # فرصة أعلى للارتفاع
                    opportunities.append({
                        'symbol': symbol,
                        'price': price,
                        'change': change,
                        'score': opportunity_score
                    })
                    
                    print(f"{symbol:15} | ${price:14.8f} | {change:+14.2f}% | {opportunity_score:14.1f}")
                
                time.sleep(0.1)
            except Exception as e:
                pass
        
        if not opportunities:
            print("\n⚠️ لم يتم العثور على فرص الآن")
            print("نصيحة: حاول في أوقات اخرى أو ابدأ بـ $50 للحصول على فرص أفضل\n")
            return False
        
        # ترتيب حسب أفضل فرصة
        opportunities.sort(key=lambda x: x['score'], reverse=True)
        best_coin = opportunities[0]
        
        print(f"\n{'='*80}")
        print(f"✅ أفضل فرصة حالياً: {best_coin['symbol']}")
        print(f"{'='*80}\n")
        
        return self._execute_quick_trade(best_coin)
    
    def _execute_quick_trade(self, coin):
        """تنفيذ الصفقة السريعة"""
        
        print(f"💰 تفاصيل الصفقة:")
        print(f"   العملة:        {coin['symbol']}")
        print(f"   السعر:         ${coin['price']:.8f}")
        print(f"   الرصيد:        $10.00\n")
        
        # حساب كمية الشراء
        entry_price = coin['price']
        amount = 10.0 / entry_price
        
        print(f"📈 سيناريو الصفقة:")
        print(f"   الكمية:        {amount:.8f}")
        print(f"   سعر الدخول:    ${entry_price:.8f}")
        
        # حساب نقاط الخروج
        exit_points = [
            {'percent': 2, 'price': entry_price * 1.02, 'profit': 10 * 0.02},
            {'percent': 3, 'price': entry_price * 1.03, 'profit': 10 * 0.03},
            {'percent': 5, 'price': entry_price * 1.05, 'profit': 10 * 0.05},
            {'percent': 10, 'price': entry_price * 1.10, 'profit': 10 * 0.10},
            {'percent': 50, 'price': entry_price * 1.50, 'profit': 10 * 0.50},
        ]
        
        print(f"\n📊 نقاط الخروج المحتملة:")
        print(f"{'ارتفاع':10} | {'سعر الخروج':18} | {'الربح':10} | {'الرصيد النهائي':15}")
        print("─" * 60)
        
        for point in exit_points:
            final_balance = 10 + point['profit']
            marker = "✅ الهدف!" if final_balance >= 15 else "⚠️"
            print(f"{point['percent']:+9.0f}% | ${point['price']:17.8f} | ${point['profit']:9.2f} | ${final_balance:14.2f} {marker}")
        
        print(f"\n{'='*80}\n")
        
        return True
    
    def real_time_simulator(self, symbol='DOGE/USDT', duration_minutes=30):
        """محاكي المتابعة الفعلية"""
        
        print(f"\n{'='*80}")
        print(f"🎮 محاكي المتابعة الفعلية")
        print(f"{'='*80}")
        print(f"العملة:         {symbol}")
        print(f"المدة:          {duration_minutes} دقيقة")
        print(f"الرصيد:         $10.00")
        print(f"الهدف:          $15.00 (50%+)\n")
        
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            entry_price = ticker['last']
            amount = 10.0 / entry_price
            
            print(f"{'الوقت':10} | {'السعر':15} | {'الربح':12} | {'الرصيد':12} | {'الحالة':15}")
            print("─" * 70)
            
            start_time = time.time()
            elapsed = 0
            price_history = [entry_price]
            
            while elapsed < (duration_minutes * 60):
                try:
                    ticker = self.exchange.fetch_ticker(symbol)
                    current_price = ticker['last']
                    
                    price_change = ((current_price - entry_price) / entry_price) * 100
                    profit = amount * (current_price - entry_price)
                    final_balance = 10 + profit
                    
                    elapsed = int((time.time() - start_time))
                    minutes = elapsed // 60
                    
                    # تحديث سريع كل 30 ثانية
                    if elapsed % 30 == 0:
                        if final_balance >= 15:
                            status = "🎉 تم الهدف!"
                        elif final_balance >= 12:
                            status = "✅ رابح"
                        elif final_balance >= 10:
                            status = "➡️ محايد"
                        else:
                            status = "⚠️ خسارة"
                        
                        time_str = f"{minutes}:{elapsed%60:02d}"
                        print(f"{time_str:10} | ${current_price:14.8f} | ${profit:+11.4f} | ${final_balance:11.2f} | {status:15}")
                    
                    # خروج سريع عند الهدف
                    if final_balance >= 15:
                        print("\n" + "="*70)
                        print(f"🎉 تم! تحويل $10 إلى ${final_balance:.2f} في {minutes} دقيقة!")
                        print("="*70)
                        return True
                    
                    time.sleep(5)
                    
                except Exception as e:
                    time.sleep(5)
                    continue
            
            # النتيجة النهائية
            ticker = self.exchange.fetch_ticker(symbol)
            current_price = ticker['last']
            profit = amount * (current_price - entry_price)
            final_balance = 10 + profit
            
            print("\n" + "="*70)
            print(f"📊 النتيجة النهائية بعد {duration_minutes} دقيقة:")
            print(f"   الرصيد:        ${final_balance:.2f}")
            print(f"   الربح:         ${profit:+.4f}")
            print(f"   النسبة:        {(profit/10)*100:+.2f}%")
            
            if final_balance >= 15:
                print(f"   ✅ تم تحقيق الهدف!")
            else:
                print(f"   ⚠️ لم يتم تحقيق الهدف - حاول في وقت آخر")
            print("="*70 + "\n")
            
            return final_balance >= 15
            
        except Exception as e:
            print(f"❌ خطأ: {e}")
            return False


def main():
    """البرنامج الرئيسي"""
    
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + "💰 تحويل $10 إلى $15 السريع".center(78) + "║")
    print("║" + "هدف واضح + خطة محددة + نتائج فعلية".center(78) + "║")
    print("║" + " "*78 + "║")
    print("╚" + "="*78 + "╝\n")
    
    bot = Quick10To15Bot()
    
    while True:
        print("="*80)
        print("اختر الخيار:")
        print("="*80)
        print("1. 🔍 مسح العملات السريعة والفرص الحالية")
        print("2. 🎮 محاكاة الصفقة في الوقت الفعلي")
        print("3. 📊 معلومات مهمة عن التحويل السريع")
        print("4. 🚀 نصائح وتكتيكات")
        print("5. ❌ خروج")
        print("="*80)
        
        choice = input("\nاختر (1-5): ").strip()
        
        if choice == "1":
            success = bot.strategy_quick_win()
            if not success:
                print("\n💡 نصيحة: في بعض الأوقات لا تكون هناك فرص جيدة")
                print("   الحل: ابدأ برأس مال أكبر ($50+) أو انتظر أوقات تقلب أفضل")
        
        elif choice == "2":
            symbol = input("أدخل رمز العملة (مثل DOGE/USDT): ").strip().upper() or "DOGE/USDT"
            minutes = int(input("كم دقيقة تريد المحاكاة؟ (1-120): ").strip() or "30")
            bot.real_time_simulator(symbol, minutes)
        
        elif choice == "3":
            print_info()
        
        elif choice == "4":
            print_tips()
        
        elif choice == "5":
            print("\nتوفيق الله عليك! 🤝\n")
            break
        
        else:
            print("❌ اختيار غير صحيح")


def print_info():
    """معلومات مهمة"""
    print("\n" + "="*80)
    print("ℹ️  معلومات مهمة عن تحويل $10 إلى $15")
    print("="*80 + "\n")
    
    print("الحقيقة الصادقة:")
    print("────────────────")
    print("✓ يمكن تحقيق 50% في ساعات أو أيام")
    print("✓ لكن الاحتمالية ليست عالية جداً")
    print("✓ يحتاج إلى حظ + مهارة + توقيت\n")
    
    print("أفضل السيناريوهات:")
    print("──────────────────")
    print("1️⃣ عملة ترتفع 50%+ في 24 ساعة (حادث)")
    print("2️⃣ دخول في نقطة منخفضة جداً + شراء حجم كبير")
    print("3️⃣ مراقبة السوق 24/7 + تنفيذ سريع\n")
    
    print("الصعوبات:")
    print("─────────")
    print("❌ $10 مبلغ صغير جداً - العمولات تأكل أرباحك")
    print("❌ 50% ارتفاع سريع جداً - نادر جداً")
    print("❌ تقلبات السوق لا يمكن التنبؤ بها\n")
    
    print("الحل الواقعي:")
    print("──────────────")
    print("💡 ابدأ برأس مال أكبر: $50 أو $100")
    print("💡 توقع نسبة معقولة: 10-20% في الأسبوع")
    print("💡 تعلم قبل التجارة الفعلية\n")
    
    print("="*80 + "\n")


def print_tips():
    """نصائح وتكتيكات"""
    print("\n" + "="*80)
    print("💡 نصائح وتكتيكات للتحويل السريع")
    print("="*80 + "\n")
    
    tips = [
        ("الوقت", "الأفضل هو أوقات تقلب السوق (صباح آسيا وأوروبا وأمريكا)"),
        ("العملات", "اختر العملات الصغيرة المتقلبة (Altcoins)"),
        ("الدخول", "ادخل عندما تنخفض العملة قليلاً (نقطة دعم)"),
        ("الخروج", "اخرج بسرعة عند الربح الصغير"),
        ("التوقف", "إذا خسرت 20%، توقف وابدأ من جديد"),
        ("الحجم", "استخدم 95% من رأس المال في صفقة واحدة"),
        ("المراقبة", "لا تترك الشاشة - راقب مباشرة"),
        ("الحظ", "الحظ عامل مهم جداً - لا تعتمد عليه"),
    ]
    
    for title, desc in tips:
        print(f"📌 {title:12} → {desc}")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()
