import json
from channels.generic.websocket import AsyncWebsocketConsumer


class StreamConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.channel_name_param = self.scope['url_route']['kwargs'].get('channel')
        self.group_name = f"stream_{self.channel_name_param}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if text_data:
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'stream.message',
                    'event': 'client_message',
                    'data': json.loads(text_data),
                }
            )

    async def stream_message(self, event):
        await self.send(text_data=json.dumps({
            'event': event.get('event'),
            'data': event.get('data'),
        }))
