import json
from urllib import request
url = 'http://127.0.0.1:5000/api/extract-playlist'
data = json.dumps({'playlist_url':'https://www.youtube.com/playlist?list=PL9ooVrP1hQOE5dmqWrYQqQTX-FFyfYdLf'}).encode('utf-8')
req = request.Request(url, data=data, headers={'Content-Type':'application/json'}, method='POST')
try:
    with request.urlopen(req) as resp:
        print('Status:', resp.status)
        print(resp.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
