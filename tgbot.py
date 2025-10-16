'''Начало бота по биологии'''
import random
import sqlite3
import telebot
from telebot import types
from random import *
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

'''Заменить темы на задания для блока егэ, для всеросса оставить темы'''
TOKEN = ''
bot = telebot.TeleBot(TOKEN)
data = {}
order = []
expla = None
current_score = 0
DB_PATH = './BioTop1.bd'
#deepseekAPI = 'sk-5847ab79a0254fe1ab7935bcab43bd92'
#API_URL = "https://api.deepseek.com/v1/chat/completions"

def diff(x, x1):
    ''' Чтобы вопросы не повторялись'''
    if x:
        if len(x1) == len(x):
            for elem in x1:
                x1.remove(elem)
        else:
            for i in x1:
                if i in x:
                    x.remove(i)
        return x
def notification():
    currenttime = datetime.now()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT Chat_id, Last FROM Progress')
    dt = cur.fetchall()
    for id, last in dt:
        last_sent = datetime.fromisoformat(last) if last else None
        if last_sent is None or (currenttime - last_sent) >= timedelta(hours = 12):
            try:
                text = 'Ежедневная пятиминутка заданий! Сигма, нужно ботать! /start'
                bot.send_message(id, text)
                last_sent = datetime.now().isoformat()
                cur.execute('UPDATE Progress SET Last = ? WHERE Chat_id = ?', (last_sent, id))
                conn.commit()
            except Exception as e:
                pass
    conn.close()
try:
    scheduler = BackgroundScheduler()
    scheduler.add_job(func = notification, trigger = 'interval', hours = 12)
    scheduler.start()
except Exception:
    pass





@bot.message_handler(commands=['start'])
def start(message):
    global current_score
    current_score = 0
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS Progress (
    id_user INTEGER PRIMARY KEY AUTOINCREMENT,
    Name VARCHAR(16) NOT NULL UNIQUE,
    Chat_id INTEGER,
    Score INTEGER,
    Last TIMESTAMP
    )
    '''
    )
    try:
        name = message.from_user.username
        chat_id = message.chat.id
        cur.execute('''INSERT INTO Progress (Name, Score, Chat_id, Last) VALUES(?, ?, ?, ?)''', (name,0,chat_id, None))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        conn.close()

    markup = types.InlineKeyboardMarkup()
    Greet_text = f'''
    Привет! Это бот-викторина для подготовки к ЕГЭ и олимпиадам по биологии!
    Вы можете выбрать один из 3 уровней сложности: ЕГЭ, Заключительный этап или Региональный этап Всероссийской олимпиады школьников.
    /help для списка всех команд'''
    btn1 = types.InlineKeyboardButton('Тесты', callback_data='test')
    markup.add(btn1)
    bot.send_message(message.chat.id, Greet_text, reply_markup=markup)
@bot.message_handler(commands=['top'])
def top(message):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT Name, Score FROM Progress ORDER BY Score DESC')
    top = cur.fetchall()
    text = 'Рейтинг сигм:\n'
    for i, elem in enumerate(top):
        line = f'{i + 1} - {elem[0]} {elem[1]}\n'
        text += line
    bot.send_message(message.chat.id, text)
@bot.message_handler(commands=['score'])
def score(message):
    text = f'Ваши очки за сессию - {current_score}'
    bot.send_message(message.chat.id, text)
@bot.message_handler(commands=['help'])
def help(message):
    text = '''Список активных команд:
    /start - начало
    /score - посмотреть очки за сессию
    /totalscore - посмотреть все очки
    /top - список лидеров'''
    bot.send_message(message.chat.id, text)
@bot.message_handler(commands=['totalscore'])
def t_score(message):
    conn =sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    name = message.from_user.username
    cur.execute('SELECT Score FROM Progress WHERE Name = ?', (name,))
    t_sc = cur.fetchone()
    text = f'Ваш score - {t_sc[0]}'
    bot.send_message(message.chat.id, text)

@bot.message_handler(content_types=['text'])
def ans_get(message):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = ?', (data['correct']['id'], '1'))
        cor = cur.fetchall()
        conn.close()
        markup = types.InlineKeyboardMarkup(row_width=2)
        btn1 = types.InlineKeyboardButton('Еще задания!', callback_data=data['correct']['topic'])
        btn2 = types.InlineKeyboardButton('Другая тема!', callback_data='ege_type')
        btn3 = types.InlineKeyboardButton("Объяснение", callback_data='exp')
        markup.add(btn1, btn2, btn3)
        if data['correct']['ans'] == message.text:
            bot.send_message(message.chat.id, 'Правильно! Что за сигма!', reply_markup=markup)
            global current_score
            current_score += 1
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            name = message.from_user.username
            cur.execute('SELECT Score FROM Progress WHERE Name = ?', (name,))
            a = cur.fetchone()
            new_score = a[0] + 1
            cur.execute('UPDATE Progress SET Score = ? WHERE Progress.Name = ?', (new_score, name,))
            conn.commit()
            conn.close()
        else:
            bot.send_message(message.chat.id, f'Неверно! Пока ты фембойчик! Правильный ответ - {cor[0][0]}', reply_markup=markup)
    except Exception:
        pass


@bot.callback_query_handler(func = lambda call: True)
def test_str(call):
    try:
        if call.data == 'exp':
            bot.answer_callback_query(call.id)
            markup = types.InlineKeyboardMarkup(row_width=2)
            btn1 = types.InlineKeyboardButton('Еще задания!', callback_data=data['correct']['topic'])
            btn2 = types.InlineKeyboardButton('Другая тема!', callback_data='ege_type')
            markup.add(btn1, btn2)
            bot.send_message(call.message.chat.id, data['correct']['exp'], reply_markup=markup)
        elif call.data == 'test':
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, 'Удачи!')

            markup1 = types.InlineKeyboardMarkup()

            btn1 = types.InlineKeyboardButton('ЕГЭ', callback_data='ege_type')
            markup1.add(btn1)

            bot.send_message(call.message.chat.id, 'Выберите тип заданий!', reply_markup=markup1)

        elif call.data == 'ege_type':
            bot.answer_callback_query(call.id)
            markup_f = types.InlineKeyboardMarkup()
            btn0 = types.InlineKeyboardButton('1', callback_data='1')
            btn1 = types.InlineKeyboardButton('3', callback_data = '3')
            btn2 = types.InlineKeyboardButton('4', callback_data='4')
            btn3 = types.InlineKeyboardButton('5', callback_data='5')
            btn4 = types.InlineKeyboardButton('7', callback_data='7')
            btn5 = types.InlineKeyboardButton('8', callback_data='8')
            btn6 = types.InlineKeyboardButton('11', callback_data= '11')
            btn7 = types.InlineKeyboardButton('12', callback_data='12')
            btn8 = types.InlineKeyboardButton('2', callback_data='2')
            btn9 = types.InlineKeyboardButton('16', callback_data='16')
            btn10 = types.InlineKeyboardButton('17', callback_data='17')
            btn11 = types.InlineKeyboardButton('19', callback_data='19')
            markup_f.add(btn0, btn8, btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn9, btn10, btn11)
            bot.send_message(call.message.chat.id, 'Выберите линию заданий!', reply_markup=markup_f)
        elif call.data == '3':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)

            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()



            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': '3', 'from': 'ege', 'exp': expla[0][0]}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '5':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)

            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()

            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                cur.execute('SELECT image_data FROM Question where question_id = ?', (question_data[0][1],))
                ph = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': '5', 'from': 'ege', 'exp': expla[0][0]}
                    try:

                        with open(f'./{question_data[0][1]}.png', 'wb') as file:
                            file.write(ph[0][0])
                        file = open(f'./{question_data[0][1]}.png', 'rb')
                        bot.send_photo(call.message.chat.id, file)
                        bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
                    except Exception as e:
                        bot.send_message(call.message.chat.id, e)
        elif call.data == '1':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)

            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()

            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])


                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                cur.execute('SELECT image_data FROM Question where question_id = ?', (question_data[0][1],))
                ph = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': '1', 'from': 'ege', 'exp': expla[0][0]}
                    try:

                        with open(f'./{question_data[0][1]}.png', 'wb') as file:
                            file.write(ph[0][0])
                        file = open(f'./{question_data[0][1]}.png', 'rb')
                        bot.send_photo(call.message.chat.id, file)
                        bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
                    except Exception as e:
                        bot.send_message(call.message.chat.id, e)





        elif call.data == '4':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': '4', 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '7':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '12':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '8':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")

        elif call.data == '11':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '2':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)

            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?',
                        (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1',
                            (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans': correct_answer_data[0][0],
                                       'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '16':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '17':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        elif call.data == '19':
            bot.answer_callback_query(call.id)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('SELECT question_id FROM Question WHERE topic = ?', (call.data,))
            x = cur.fetchall()
            num = [y[0] for y in x]

            num_m = diff(num, order)

            num1 = choice(num_m)


            cur.execute('SELECT text, question_id FROM Question WHERE topic = ? AND Question.question_id = ?', (call.data, num1,))
            question_data = cur.fetchall()
            if question_data:
                bot.send_message(call.message.chat.id, question_data[0][0])
                order.append(question_data[0][1])

                cur.execute('SELECT text FROM Answers WHERE question_id = ? and is_correct = 1', (question_data[0][1],))
                correct_answer_data = cur.fetchall()
                cur.execute('SELECT text from Explanations WHERE question_id = ?', (question_data[0][1],))
                expla = cur.fetchall()
                if correct_answer_data:
                    answer_data = correct_answer_data[0][0]
                    data['correct'] = {'id': question_data[0][1], 'ans' : correct_answer_data[0][0], 'topic': call.data, 'exp': expla}

                    bot.send_message(call.message.chat.id, "Напишите ваш ответ:")
        conn.close()
    except Exception as e:
        print(f"Ошибка в обработке callback: {e}")
        bot.answer_callback_query(call.id, "Произошла ошибка")


bot.polling(none_stop=True)





