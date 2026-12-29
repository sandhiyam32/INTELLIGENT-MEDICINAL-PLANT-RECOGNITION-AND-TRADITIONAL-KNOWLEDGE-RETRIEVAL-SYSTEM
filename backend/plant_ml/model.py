def build_model(num_classes, input_shape=(224, 224, 3), dropout_rate=0.2):
    """Create a MobileNetV2 transfer-learning classifier for a supplied class count."""
    if num_classes < 2:
        raise ValueError("num_classes must be at least 2.")

    import tensorflow as tf

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=input_shape, name="plant_image")
    features = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.05),
        tf.keras.layers.RandomZoom(0.12),
        tf.keras.layers.RandomContrast(0.12),
    ], name="image_augmentation")(inputs)
    features = tf.keras.applications.mobilenet_v2.preprocess_input(features)
    features = base_model(features, training=False)
    features = tf.keras.layers.GlobalAveragePooling2D(name="global_average_pooling")(features)
    features = tf.keras.layers.Dropout(dropout_rate, name="dropout")(features)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="plant_class")(features)
    model = tf.keras.Model(inputs, outputs, name="medicinal_plant_mobilenet_v2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model
