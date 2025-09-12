import telebot
from config import TOKEN, currency
from extensions import APIException, question

bot = telebot.TeleBot(TOKEN)
@bot.message_handler(commands=['values'])
def value(message):
    text = 'Доступные валюты:'
    for key in currency.keys():
        text = '\n'.join([text, key])
    bot.send_message(message.chat.id, text)
@bot.message_handler(commands=['start', 'help'])
def intro(message):
    text = 'Привет! Это бот для конвертации валют.\nВведи запрос в формате\n<валюта, стоимость которой надо узнать><валюта-основание><количество>\n/values - доступные валюты'
    bot.reply_to(message, text)
@bot.message_handler(content_types=['text'])
def ex(message):
    try:
        values = message.text.split(' ')
        if len(values) != 3:
            raise APIException('Неправильный формат ввода')
        base, quote, amount = values

        res = question.get_price(base, quote, amount)
        bot.send_message(message.chat.id, res)
    except APIException as e:
        bot.reply_to(message, e)

    except Exception as e:
        bot.reply_to(message, e)




bot.polling(none_stop=True)
