const amqp = require("amqplib");
async function main(){
    try{
        const connection = await amqp.connect("amqp://admin:admin@localhost:5672");
        const channel = await connection.createChannel();

        const exchangerName = "node-notifications";
        await channel.assertExchange(exchangerName, "direct", {durable: true});

        const messages = [
            {routingKey: "mail.info", message: "Email: Binvenue utilisateur!"},
            {routingKey: "mail.warning", message: "Email: Votre mot de passe est expiré!"},
            {routingKey: "mail.error", message: "Email: Votre compte a été bloqué!"},
            {routingKey: "sms.info", message: "SMS: Votre compte a été créé!"},
            {routingKey: "sms.warning", message: "SMS: Votre mot de passe est expiré!"},
            {routingKey: "sms.error", message: "SMS: Votre compte a été bloqué!"},
        ];

        for (const {routingKey, message} of messages){
            channel.publish(exchangerName, routingKey, Buffer.from(message), {persistent: true});
            console.log(`[x] Sent '${message}' with routing key '${routingKey}'`);
        }

        setTimeout(() => {
            connection.close();
            process.exit(0);
        }, 500);
    }catch(error){
        console.error(error);
    }
}

main();