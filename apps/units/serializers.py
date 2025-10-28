from rest_framework import serializers
from rest_framework.serializers import ImageField

from apps.owners.models import Owner
from apps.payments import utils as pay_utils
from apps.payments.serializers import OccasionalPaymentSimpleSerializer
from apps.units.models import Unit, UnitImage


class UnitListSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source="city.name", read_only=True)
    district_name = serializers.CharField(source="district.name", read_only=True)
    current_tenant_name = serializers.SerializerMethodField()
    cover_image = serializers.SerializerMethodField()

    class Meta:
        model = Unit
        fields = [
            "id",
            "name",
            "location_text",
            "city_name",
            "district_name",
            "current_tenant_name",
            "price_per_day",
            "type",
            "status",
            "lease_start",
            "lease_end",
            "cover_image",
        ]
        read_only_fields = fields

    def get_current_tenant_name(self, obj: Unit):
        ct = getattr(obj, "current_tenant", None)
        return (ct or {}).get("name") if ct else None

    def get_cover_image(self, obj: Unit):
        # Default to the first image as the cover image
        first_image = obj.images.first()
        if not first_image or not getattr(first_image, "image", None):
            return None
        try:
            url = first_image.image.url
        except Exception:
            return None
        request = self.context.get("request") if hasattr(self, "context") else None
        return request.build_absolute_uri(url) if request else url


class UnitSerializer(serializers.ModelSerializer):
    images = serializers.ListField(child=serializers.ImageField(), write_only=True, required=False)
    owner = serializers.PrimaryKeyRelatedField(queryset=Owner.objects.all())
    bedrooms = serializers.IntegerField(required=True)
    bathrooms = serializers.IntegerField(required=True)
    area = serializers.IntegerField(required=True)

    class Meta:
        model = Unit
        fields = "__all__"

    def create(self, validated_data):
        images = validated_data.pop("images", [])
        unit = super().create(validated_data)

        for image in images:
            UnitImage.objects.create(unit=unit, image=image)

        unit.update_status()
        return unit

    def update(self, instance, validated_data):
        images = validated_data.pop("images", None)
        unit = super().update(instance, validated_data)

        if images is not None:
            instance.images.all().delete()
            for image in images:
                UnitImage.objects.create(unit=unit, image=image)

        unit.update_status()
        return unit

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation["details"] = {
            "type": instance.type,
            "bedrooms": instance.bedrooms,
            "bathrooms": instance.bathrooms,
            "area": instance.area,
        }
        # Include related images with absolute URLs when possible
        request = self.context.get("request") if hasattr(self, "context") else None
        image_urls = []
        for image in instance.images.all():
            try:
                url = image.image.url
            except Exception:
                url = None
            if not url:
                continue
            image_urls.append(request.build_absolute_uri(url) if request else url)
        representation["images"] = image_urls

        # Add payments summary via utils (occasional payments quick summary)
        try:
            summary = pay_utils.unit_payments_summary(instance.id)
            representation["payments_summary"] = {
                "total_occasional_payment": f"{summary['total_occasional_payment']:.2f}",
                "total_occasional_payment_last_month": f"{summary['total_occasional_payment_last_month']:.2f}",
                "last_month_payments": OccasionalPaymentSimpleSerializer(summary["last_month_qs"], many=True).data,
            }
        except Exception:
            representation["payments_summary"] = {
                "total_occasional_payment": "0.00",
                "total_occasional_payment_last_month": "0.00",
                "last_month_payments": [],
            }

        # Embed full unit payment analytics (rent + deductions + shares) by calling the existing util
        representation["unit_payment_summary"] = pay_utils.calculate_unit_payment_summary(instance.id)

        # New: include rent payment history for this unit
        try:
            rents_qs = (
                instance.rents.all()
                .only("total_amount", "payment_date", "payment_status", "id")
                .order_by("-payment_date", "-id")
            )
            history = []
            for r in rents_qs:
                # format amount with 2 decimals; date as ISO string
                amount_str = f"{r.total_amount:.2f}" if r.total_amount is not None else "0.00"
                # format date as yyyy-mm-dd (date-only)
                if getattr(r, "payment_date", None):
                    try:
                        date_val = r.payment_date.date().isoformat()
                    except Exception:
                        date_val = r.payment_date.strftime("%Y-%m-%d")
                else:
                    date_val = None
                status_val = getattr(r, "payment_status", None)
                history.append(
                    {
                        "amount": amount_str,
                        "date": date_val,
                        "status": status_val,
                    }
                )
            representation["rent_payment_history"] = history
        except Exception:
            representation["rent_payment_history"] = []

        return representation


class UnitImageSerializer(serializers.ModelSerializer):
    image = ImageField()

    class Meta:
        model = UnitImage
        fields = ["id", "unit", "image"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Ensure image is absolute URL
        request = self.context.get("request") if hasattr(self, "context") else None
        url = data.get("image")
        if url and request:
            data["image"] = request.build_absolute_uri(url)
        return data
