import logging
from typing import List
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Prompt
from .serializers import PromptSerializer, RegisterSerializer
from .throttling import BurstRateThrottle, SustainedRateThrottle
from .utils import top_k_similar, simple_llm_response

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([BurstRateThrottle, SustainedRateThrottle])
def create_prompt(request):
    serializer = PromptSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    prompt_text: str = serializer.validated_data['prompt_text']

    response_text = simple_llm_response(prompt_text)
    prompt = Prompt.objects.create(
        user=request.user,
        prompt_text=prompt_text,
        response_text=response_text,
    )

    send_via_ws = str(request.data.get('send_via_ws', 'false')).lower() in ['1', 'true', 'yes']
    channel = request.data.get('channel')
    if send_via_ws and channel:
        try:
            channel_layer = get_channel_layer()
            group_name = f"stream_{channel}"
            payload = {
                'type': 'stream.message',
                'event': 'prompt_created',
                'data': {
                    'id': prompt.id,
                    'prompt_text': prompt.prompt_text,
                    'response_text': prompt.response_text,
                    'created_at': prompt.created_at.isoformat(),
                }
            }
            async_to_sync(channel_layer.group_send)(group_name, payload)
        except Exception:
            logger.exception('Failed to send websocket message')

    return Response(PromptSerializer(prompt).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def similar_prompts(request):
    query = request.query_params.get('prompt')
    top_k = int(request.query_params.get('k', 5))
    if not query:
        return Response({'detail': 'Missing query param: prompt'}, status=status.HTTP_400_BAD_REQUEST)

    prompts_qs = Prompt.objects.all().only('id', 'prompt_text')
    corpus: List[str] = [p.prompt_text for p in prompts_qs]
    indices_scores = top_k_similar(query, corpus, k=top_k)

    results = []
    for idx, score in indices_scores:
        pr = prompts_qs[idx]
        results.append({'id': pr.id, 'prompt_text': pr.prompt_text, 'score': float(score)})

    return Response({'query': query, 'results': results})


@api_view(['POST'])
@permission_classes([])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    logger.info('Registered user %s', user.username)
    return Response({'username': user.username}, status=status.HTTP_201_CREATED)
