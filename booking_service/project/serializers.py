from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Room, Booking
from datetime import date

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'password2')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Пароли не совпадают"})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        user.is_admin = False
        user.save()
        return user

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'

class BookingSerializer(serializers.ModelSerializer):
    room_name = serializers.ReadOnlyField(source='room.name')
    user_username = serializers.ReadOnlyField(source='user.username')
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Booking
        fields = ('id', 'room', 'room_name', 'user', 'user_username',
                  'start_date', 'end_date', 'total_price', 'created_at')
        read_only_fields = ('user', 'total_price', 'created_at')

    def validate(self, data):
        room = data.get('room')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        user = self.context['request'].user

        if start_date >= end_date:
            raise serializers.ValidationError("Дата окончания должна быть позже даты начала")

        if start_date < date.today():
            raise serializers.ValidationError("Нельзя бронировать номера в прошлом")

        overlapping = Booking.objects.filter(
            room=room,
            start_date__lt=end_date,
            end_date__gt=start_date
        )
        if self.instance:
            overlapping = overlapping.exclude(pk=self.instance.pk)

        if overlapping.exists():
            raise serializers.ValidationError("Номер уже забронирован на выбранные даты")

        days = (end_date - start_date).days
        data['total_price'] = days * room.price_per_night
        return data

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class UserMeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'is_admin')