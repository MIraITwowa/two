from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from goodsapp.models import Goods
from userapp.models import Address, RealName
from cartapp.models import CartItem
from orderapp.models import Order, Orderitem
from .serializers import CartItemSerializer

from django.utils import timezone
import uuid


# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def add_to_cart(request, goods_id):
#     """
#     将商品添加到购物车
#     """
#     try:
#         # 获取商品数量，默认为1
#         quantity = int(request.data.get('num', 1))
#         if quantity < 1:
#             return Response({
#                 'status': 'error',
#                 'message': '商品数量必须大于0'
#             }, status=status.HTTP_400_BAD_REQUEST)
#
#         # 根据传入的商品 ID 获取商品实例
#         goods = get_object_or_404(Goods, id=goods_id)
#
#         # 查找该用户的购物车中是否存在该商品（包括已删除的）
#         cart_item = CartItem.objects.filter(
#             userInfo=request.user,
#             goods=goods
#         ).first()
#
#         if cart_item:
#             # 如果商品已存在（无论是否被标记为删除）
#             if cart_item.is_delete:
#                 # 如果商品被标记为删除，重新启用并设置新数量
#                 cart_item.is_delete = False
#                 cart_item.num = quantity
#             else:
#                 # 如果商品未被删除，增加数量
#                 cart_item.num += quantity
#             cart_item.price = goods.price  # 更新价格（以防商品价格已变）
#             cart_item.save()
#         else:
#             # 如果商品不存在，创建新记录
#             cart_item = CartItem.objects.create(
#                 userInfo=request.user,
#                 goods=goods,
#                 num=quantity,
#                 price=goods.price,
#                 is_delete=False
#             )
#
#         return Response({
#             'status': 'success',
#             'message': '商品已添加到购物车'
#         }, status=status.HTTP_201_CREATED)
#
#     except Exception as e:
#         return Response({
#             'status': 'error',
#             'message': str(e)
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_cart(request, goods_id):
    """
    将商品添加到购物车
    """
    try:
        # 获取商品数量，默认为1
        quantity = int(request.data.get('num', 1))
        if quantity < 1:
            return Response({
                'status': 'error',
                'message': '商品数量必须大于0'
            }, status=status.HTTP_400_BAD_REQUEST)

        # 根据传入的商品 ID 获取商品实例
        goods = get_object_or_404(Goods, id=goods_id)

        # 查找该用户的购物车中是否存在该商品（包括已删除的）
        cart_item = CartItem.objects.filter(
            userInfo=request.user,
            goods=goods
        ).first()

        if cart_item:
            # 如果商品已存在（无论是否被标记为删除）
            if cart_item.is_delete:
                # 如果商品被标记为删除，重新启用并设置新数量
                cart_item.is_delete = False
                cart_item.num = quantity
            else:
                # 如果商品未被删除，增加数量
                cart_item.num += quantity
            cart_item.price = goods.price  # 更新价格（以防商品价格已变）
            cart_item.save()
            return Response({
                'status': 'success',
                'message': '商品已更新到购物车'
            }, status=status.HTTP_200_OK)
        else:
            # 如果商品不存在，创建新记录
            cart_item = CartItem.objects.create(
                userInfo=request.user,
                goods=goods,
                num=quantity,
                price=goods.price,
                is_delete=False
            )
            return Response({
                'status': 'success',
                'message': '商品已添加到购物车'
            }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cart_detail(request):
    """
    获取购物车详情
    """
    try:
        # 获取当前请求用户的购物车项，并预加载商品信息
        items = CartItem.objects.select_related('goods').filter(
            userInfo=request.user,
            is_delete=False
        )

        # 使用序列化器处理数据
        serializer = CartItemSerializer(items, many=True)
        return Response({'status': 'success', 'cart': serializer.data}, status=status.HTTP_200_OK)
    except Exception as e:
        print(f"Error in cart_detail: {str(e)}")  # 添加日志
        return Response({'status': 'error', 'message': '获取购物车信息失败'},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_from_cart(request, item_id):
    """
    从购物车中移除商品
    """
    try:
        # 根据传入的购物车项 ID 从 CartItem 模型中获取对应的购物车项实例
        item = get_object_or_404(CartItem, id=item_id, userInfo=request.user)
        # 设置 is_delete 为 True，表示删除
        item.is_delete = True
        item.save()
        return Response({'status': 'success', 'message': '商品已从购物车中移除'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_cart(request, item_id):
    """
    更新购物车中的商品数量
    """
    try:
        # 根据传入的购物车项 ID 从 CartItem 模型中获取对应的购物车项实例
        item = get_object_or_404(CartItem, id=item_id, userInfo=request.user)
        # 从请求体中获取名为 'num' 的字段值，即用户输入的新数量
        num = request.data.get('num')
        # 检查获取到的数量是否存在
        if num:
            # 将获取到的数量字符串转换为整数类型
            item.num = int(num)
            # 保存更新后的购物车项实例到数据库
            item.save()
            return Response({'status': 'success', 'message': '购物车已更新'}, status=status.HTTP_200_OK)
        else:
            return Response({'status': 'error', 'message': '数量不能为空'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 重复的结算逻辑
# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def checkout(request):
#     """
#     结账
#     """
#     try:
#         # 检查实名认证状态
#         real_name = RealName.objects.filter(rUserInfo=request.user).first()
#         if not real_name or not real_name.is_verified:
#             return Response({
#                 'status': 'error',
#                 'message': '请先完成实名认证'
#             }, status=status.HTTP_400_BAD_REQUEST)
#
#         # 获取当前用户默认地址 - 注意这里使用的是 isdefault 字段
#         # 获取选择的地址
#         address_id = request.data.get('address_id')
#         try:
#             address = Address.objects.get(id=address_id, aUserInfo=request.user)
#         except Address.DoesNotExist:
#             return Response({
#                 'status': 'error',
#                 'message': '收货地址不存在'
#             }, status=status.HTTP_400_BAD_REQUEST)
#
#         # 获取当前请求用户的购物车项
#         cart_items = CartItem.objects.filter(
#             userInfo=request.user,
#             is_delete=False
#         ).select_related('goods')
#
#         if not cart_items.exists():
#             return Response(
#                 {'status': 'error', 'message': '购物车为空'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
#
#         # 生成订单号和交易编号
#         order_num = uuid.uuid4().hex[:32]
#         trade_no = f"TRADE{timezone.now().strftime('%Y%m%d%H%M%S')}"
#
#         # 计算总价
#         total_amount = sum(item.num * item.goods.price for item in cart_items)
#
#         # 创建订单 - 使用正确的字段名
#         order = Order.objects.create(
#             userinfo=request.user,  # 使用模型中定义的 userinfo 字段
#             address=address,
#             order_num=order_num,
#             trade_no=trade_no,
#             total_amount=total_amount,
#             status='待支付',
#             pay='alipay'
#         )
#
#         # 批量创建订单项 - 使用正确的字段名
#         order_items = []
#         for item in cart_items:
#             order_items.append(
#                 Orderitem(
#                     order=order,
#                     goods=item.goods,
#                     quantity=item.num,  # 使用 quantity 字段存储数量
#                     count=item.goods.price  # 使用 count 字段存储价格
#                 )
#             )
#         Orderitem.objects.bulk_create(order_items)
#
#         # 标记购物车项为已删除
#         cart_items.update(is_delete=True)
#
#         return Response(
#             {
#                 'status': 'success',
#                 'message': '订单已创建',
#                 'order_id': order.id,
#                 'total_amount': float(total_amount),  # 转换为浮点数，因为模型使用的是 FloatField
#                 'order_num': order_num,
#                 'trade_no': trade_no
#             },
#             status=status.HTTP_201_CREATED
#         )
#
#     except Exception as e:
#         import traceback
#         traceback.print_exc()  # 打印详细错误信息到控制台
#         return Response(
#             {'status': 'error', 'message': f'结算失败: {str(e)}'},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )





# import os
# import django
#
# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "crossborder_trade.settings")
# django.setup()
# from rest_framework.response import Response
# from django.db import transaction
# from django.utils import timezone
# import uuid
# import redis
# from django.shortcuts import get_object_or_404
# from rest_framework.decorators import api_view, permission_classes
# from rest_framework.permissions import IsAuthenticated
# from rest_framework import status
# from goodsapp.models import Goods
# from userapp.models import Address, RealName
# from cartapp.models import CartItem
# from orderapp.models import Order, Orderitem
# from cartapp.tasks import process_order_notification  # 正确的导入路径  # 导入Celery任务
# from crossborder_trade.kafka_producer import send_stock_change_message  # 导入Kafka生产者
#
# # Redis连接（从settings读取配置）
# from django.conf import settings
#
# REDIS_CONN = redis.Redis(
#     host=settings.REDIS_HOST,
#     port=settings.REDIS_PORT,
#     db=settings.REDIS_DB,
#     decode_responses=True
# )
#
# # 常量定义
# ORDER_EXPIRE_SEC = 15 * 60  # 订单有效期15分钟
# REDIS_IDEMPOTENT_KEY = "checkout:idempotent:{}:{}"  # 幂等键
# REDIS_STOCK_LOCK_KEY = "checkout:stock:lock:{}"  # 库存锁
# REDIS_CART_CACHE_KEY = "cart:user:{}"  # 购物车缓存键
#
#
# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def checkout(request):
#     """高并发结算接口：集成Redis锁、Celery异步、Kafka消息"""
#     try:
#         user = request.user
#         idempotent_id = request.data.get("idempotent_id")
#         if not idempotent_id:
#             return Response(
#                 {"error": "请传入idempotent_id"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
#
#         # 1. 幂等性控制（Redis分布式锁）
#         redis_idem_key = REDIS_IDEMPOTENT_KEY.format(user.id, idempotent_id)
#         if not REDIS_CONN.setnx(redis_idem_key, "processing"):
#             if REDIS_CONN.get(redis_idem_key) == "success":
#                 return Response({
#                     "status": "success",
#                     "message": "订单已创建",
#                     "order_id": REDIS_CONN.get(f"{redis_idem_key}:order_id")
#                 })
#             return Response(
#                 {"error": "订单处理中，请稍后"},
#                 status=status.HTTP_409_CONFLICT
#             )
#         REDIS_CONN.expire(redis_idem_key, ORDER_EXPIRE_SEC)
#
#         # 2. 用户状态校验
#         real_name = RealName.objects.filter(rUserInfo=user, is_verified=True).first()
#         if not real_name:
#             REDIS_CONN.delete(redis_idem_key)
#             return Response(
#                 {"error": "请完成实名认证"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
#
#         address = get_object_or_404(Address, id=request.data.get("address_id"), aUserInfo=user)
#
#         # 3. 核心事务处理
#         with transaction.atomic():
#             # 获取购物车项（带行锁）
#             cart_item_ids = request.data.get("cart_item_ids", [])
#             cart_filter = {"userInfo": user, "is_delete": False}
#             if cart_item_ids:
#                 cart_filter["id__in"] = cart_item_ids
#
#             cart_items = CartItem.objects.select_for_update().filter(**cart_filter).select_related("goods")
#             if not cart_items.exists():
#                 REDIS_CONN.delete(redis_idem_key)
#                 return Response(
#                     {"error": "购物车为空"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#
#             # 库存校验与扣减
#             order_items_data = []
#             total_amount = 0
#             for item in cart_items:
#                 goods = item.goods
#                 # Redis库存预检查（减少DB压力）
#                 redis_stock_key = f"goods:stock:{goods.id}"
#                 cached_stock = REDIS_CONN.get(redis_stock_key)
#                 if cached_stock and int(cached_stock) < item.num:
#                     raise Exception(f"商品{goods.name}库存不足")
#
#                 # DB行锁校验（最终一致性）
#                 goods_locked = Goods.objects.select_for_update().get(id=goods.id)
#                 if goods_locked.stock < item.num:
#                     raise Exception(f"商品{goods.name}库存不足")
#                 if goods_locked.price != item.price:
#                     raise Exception(f"商品{goods.name}价格已更新")
#
#                 # 扣减库存并更新缓存
#                 goods_locked.stock -= item.num
#                 goods_locked.save()
#                 REDIS_CONN.set(redis_stock_key, goods_locked.stock)  # 更新缓存
#                 send_stock_change_message({  # 发送Kafka消息
#                     "goods_id": goods.id,
#                     "new_stock": goods_locked.stock,
#                     "order_id": f"pending_{uuid.uuid4().hex[:8]}"
#                 })
#
#                 # 计算金额
#                 item_amount = goods_locked.price * item.num
#                 total_amount += item_amount
#                 order_items_data.append({
#                     "goods": goods,
#                     "quantity": item.num,
#                     "count": goods_locked.price,
#                     "cart_item_id": item.id  # 关联购物车项，用于恢复
#                 })
#
#             # 创建订单
#             order = Order.objects.create(
#                 userinfo=user,
#                 address=address,
#                 order_num=uuid.uuid4().hex[:32],
#                 trade_no=f"TRADE{timezone.now().strftime('%Y%m%d%H%M%S%f')}",
#                 total_amount=total_amount,
#                 status="待支付",
#                 pay="alipay",
#                 expire_time=timezone.now() + timezone.timedelta(seconds=ORDER_EXPIRE_SEC)
#             )
#
#             # 批量创建订单项
#             for item_data in order_items_data:
#                 item_data["order"] = order
#             Orderitem.objects.bulk_create([Orderitem(**data) for data in order_items_data])
#
#             # 标记购物车项为删除
#             cart_items.update(is_delete=True)
#             # 更新购物车缓存
#             REDIS_CONN.delete(REDIS_CART_CACHE_KEY.format(user.id))
#
#         # 4. 异步处理
#         REDIS_CONN.set(redis_idem_key, "success")
#         REDIS_CONN.set(f"{redis_idem_key}:order_id", order.id)
#         # 发送订单通知（异步）
#         process_order_notification.delay(order.id)
#
#         return Response({
#             "status": "success",
#             "order_id": order.id,
#             "total_amount": float(total_amount),
#             "expire_time": order.expire_time.strftime("%Y-%m-%d %H:%M:%S")
#         }, status=status.HTTP_201_CREATED)
#
#     except Exception as e:
#         if "redis_idem_key" in locals():
#             REDIS_CONN.delete(redis_idem_key)
#         return Response(
#             {"error": f"结算失败：{str(e)}"},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )