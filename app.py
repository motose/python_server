from flask import Flask, render_template, request
import pymysql.cursors

app = Flask(__name__)

# DB接続情報
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'cocozip',
    'password': 'BB4-QerHVORyNIzr',
    'database': 'zipcode_db',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def format_zip(zipcode):
    """郵便番号を整形する関数"""
    if len(zipcode) == 7:
        return f"〒{zipcode[:3]}-{zipcode[3:]}"
    return zipcode

@app.route('/')
def index():
    q_zip = request.args.get('q', '')
    q_addr = request.args.get('addr', '')
    rows = []

    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            if q_zip:
                sql = "SELECT zipcode, prefectures, city, town FROM zipcode WHERE zipcode LIKE %s LIMIT 100"
                cursor.execute(sql, (q_zip + '%',))
                rows = cursor.fetchall()
            elif q_addr:
                sql = "SELECT zipcode, prefectures, city, town FROM zipcode WHERE CONCAT(prefectures, city, town) LIKE %s LIMIT 100"
                cursor.execute(sql, ('%' + q_addr + '%',))
                rows = cursor.fetchall()
    except Exception as e:
        print(f"Database error: {e}")
        # エラーページを表示するか、メッセージを返すかなどの処理をここに追加
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

    return render_template('index.html', q_zip=q_zip, q_addr=q_addr, rows=rows, format_zip=format_zip)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8085)
